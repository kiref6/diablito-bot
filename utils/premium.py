def es_premium(member):
    return any(role.name == "Diablito Premium" for role in member.roles)