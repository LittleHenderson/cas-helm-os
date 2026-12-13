def classify_workspace_release(item, cat_id, assisted_ids):
    if item.get('id') in assisted_ids:
        item['authorship_tier'] = 'os_engineered'
        item['authorship_label'] = 'Astra Engineering'
        item['external_code_edits'] = True
        item['authorship_note'] = f'Astra-served workspace version differs from original asset {item["id"]}'
        item['human_code_edits'] = None
    elif cat_id == 'apps_games' or item.get('authorship_tier') == 'solo_helm':
        item['authorship_tier'] = 'unverified'
        item['authorship_label'] = 'Unverified'
        item['external_code_edits'] = None
        item['authorship_note'] = 'Independent verification is missing'
        item['human_code_edits'] = None