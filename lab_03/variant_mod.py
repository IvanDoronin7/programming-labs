def find_hotspots(rack_dict, max_temp=35.0):
    """Находит стойки с превышением допустимой температуры."""
    hotspots = {}
    for rack, temperatures in rack_dict.items():
        overheating = [
            temp for temp in temperatures
            if temp > max_temp
        ]
        if overheating:
            hotspots[rack] = overheating
    return hotspots


def get_rack_averages(rack_dict):
    """Вычисляет среднюю температуру каждой стойки."""
    averages = {}
    for rack, temperatures in rack_dict.items():
        if temperatures:
            averages[rack] = round(
                sum(temperatures) / len(temperatures), 2
            )
    return averages


def get_unique_warnings(warning_events):
    """Возвращает множество уникальных аварийных стоек."""
    return {
        event["rack_id"]
        for event in warning_events
    }