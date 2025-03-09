def override_job_card_dashboard(data):
    items = data.get("transactions")[0].get("items")
    items.append("Wip Transfer")
    return data