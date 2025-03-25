# Copyright (c) 2025, qiushike and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt, getdate, nowdate
import json

class OperationPriceStrategy(Document):
	pass

@frappe.whitelist()
def get_operation_price(product, strategy, operation, price_date=None):
	"""
	根据策略获取工序价格
	
	参数:
		product: 产品代码
		strategy: 策略对象
		operation: 工序对象
		price_date: 价格日期（可选，默认为当前日期）
	
	返回:
		工序单价
	"""
	price = 0
	
	if not strategy or not operation.operation or not product:
		return price
	
	# 如果未提供日期，使用当前日期
	if not price_date:
		price_date = nowdate()
	
	# 转换为日期对象
	price_date = getdate(price_date)
	
	# 获取策略中定义的价格单据类型
	price_doctype = strategy.price_doctype
	if not price_doctype:
		return price
	
	# 获取价格单据类型的元数据
	try:
		meta = frappe.get_meta(price_doctype)
	except:
		return price
	
	# 获取价格单据类型的所有字段
	all_fields = meta._fields.copy()  # 创建一个副本，避免修改原始字典
	
	# 1. 确定匹配字段
	matching_fields = {}
	
	# 必须有operation字段用于匹配工序
	if meta.has_field("operation"):
		matching_fields["operation"] = operation.operation
		all_fields.pop("operation", None)  # 使用pop方法安全移除
	else:
		# 如果没有operation字段，无法匹配，返回0
		return price
	
	# 必须有product字段，添加产品匹配
	if meta.has_field("product"):
		matching_fields["product"] = product
		all_fields.pop("product", None)
	else:
		# 如果没有product字段，无法匹配，返回0
		return price
	
	# 必须要有 workstation 字段
	if meta.has_field("workstation"):
		matching_fields["workstation"] = operation.workstation
		all_fields.pop("workstation", None)
	else:
		# 如果没有workstation字段，无法匹配，返回0
		return price
	
	# 必须要有 rate_type 字段
	if meta.has_field("rate_type"):
		matching_fields["rate_type"] = operation.custom_rate_type
		all_fields.pop("rate_type", None)
	else:
		# 如果没有rate_type字段，无法匹配，返回0
		return price
	
	# 2. 确定日期字段
	date_fields = []
	from_date_field = None
	to_date_field = None
	if meta.has_field("from_date"):
		date_fields.append("from_date")
		from_date_field = "from_date"
		all_fields.pop("from_date", None)
	if meta.has_field("to_date"):
		date_fields.append("to_date")
		to_date_field = "to_date"
		all_fields.pop("to_date", None)
	
	# 3. 确定价格字段
	price_field = None
	if meta.has_field("service_price"):
		price_field = "service_price"
		all_fields.pop("service_price", None)
	
	if not price_field:
		frappe.msgprint(f"价格单据类型 {price_doctype} 没有价格字段")
		return price
	
	# all_fields 中剩下的字段也都需要进入到 matching_fields 中，对应的值从 operation 中获取
	for field in all_fields:
		field_value = None
		try:
			field_value = getattr(operation, field)
		except AttributeError:
			try:
				field_value = getattr(operation, "custom_" + field)
			except AttributeError:
				continue
		
		if field_value is not None:
			matching_fields[field] = field_value


	# 4. 构建查询
	filters = {k: v for k, v in matching_fields.items()}
	
	# 查询字段
	fields = [price_field]
	fields.extend(date_fields)
	
	# 5. 查询价格记录
	price_records = frappe.get_all(
		price_doctype,
		filters=filters,
		fields=fields
	)
	
	if not price_records:
		return price
	
	# 6. 筛选适用于指定日期的价格记录
	valid_price_records = []
	
	for record in price_records:
		# 将日期字段名称标准化为from_date和to_date，便于处理
		from_date = None
		to_date = None
		
		if from_date_field and record.get(from_date_field):
			from_date = getdate(record.get(from_date_field))
		
		if to_date_field and record.get(to_date_field):
			to_date = getdate(record.get(to_date_field))
		
		# 情况1：无日期限制
		if not from_date and not to_date:
			valid_price_records.append(record)
			continue
		
		# 情况2：只有开始日期
		if from_date and not to_date:
			if from_date <= price_date:  # 使用传入的价格日期
				valid_price_records.append(record)
				continue
		
		# 情况3：只有结束日期
		if not from_date and to_date:
			if price_date <= to_date:  # 使用传入的价格日期
				valid_price_records.append(record)
				continue
		
		# 情况4：有完整日期范围
		if from_date and to_date:
			if from_date <= price_date <= to_date:  # 使用传入的价格日期
				valid_price_records.append(record)
				continue
	
	if not valid_price_records:
		return price
	
	# 7. 如果有多个有效记录，按照优先级排序
	def sort_key(record):
		has_from_date = bool(from_date_field and record.get(from_date_field))
		has_to_date = bool(to_date_field and record.get(to_date_field))
		
		if has_from_date and has_to_date:
			return 1  # 完整日期范围优先级最高
		elif has_from_date and not has_to_date:
			return 2  # 只有开始日期次之
		elif not has_from_date and has_to_date:
			return 3  # 只有结束日期再次之
		else:
			return 4  # 无日期限制优先级最低
	
	valid_price_records.sort(key=sort_key)
	
	# 8. 获取优先级最高的记录的价格
	if valid_price_records:
		price = flt(valid_price_records[0].get(price_field, 0))
	
	return price


@frappe.whitelist()
def get_operation_price_for_bom(product, operation, price_date=None):
	"""
	获取BOM工序的价格（前端调用入口点）
	
	参数:
		product: 产品代码
		operation: 工序对象（字典形式、JSON字符串或DocType对象）
		price_date: 价格日期（可选，默认为当前日期）
	
	返回:
		工序单价
	"""
	# 如果operation是字符串，尝试将其解析为字典
	if isinstance(operation, str):
		operation = json.loads(operation)
	
	# 检查operation是否为Document对象，如果是则转换为字典
	if hasattr(operation, 'as_dict'):
		operation = operation.as_dict()
	elif hasattr(operation, '__dict__'):  # 处理普通Python对象
		operation = operation.__dict__
	
	if not product or not operation:
		return 0
	
	# 将字典转换为对象以兼容get_operation_price函数
	class OperationObj:
		pass
	
	op_obj = OperationObj()
	for key, value in operation.items():
		setattr(op_obj, key, value)
	
	# 获取对应计价类型的所有策略（按优先级排序）
	rate_type = operation.get("custom_rate_type")
	if not rate_type:
		return 0
	
	strategies = frappe.get_all(
		"Operation Price Strategy", 
		fields=["name", "rate_type", "price_doctype", "priority"],
		filters={"rate_type": rate_type},
		order_by="priority"  # 按优先级升序排列
	)
	
	# 遍历所有策略，直到找到价格
	price = 0
	for strategy_doc in strategies:
		strategy = frappe._dict(strategy_doc)
		price = get_operation_price(product, strategy, op_obj, price_date)
		if price > 0:
			break
	
	return price