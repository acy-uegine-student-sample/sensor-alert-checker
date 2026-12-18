import csv

THRESHOLD = 58

with open("sensor_log.csv", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)
    exceeded = []
    max_temperature_row = None
    total_temperature = 0.0
    record_count = 0
    skipped_count = 0

    for row in reader:
        temperature_value = row["온도"]
        if temperature_value is None or not temperature_value.strip():
            skipped_count += 1
            continue

        temperature = float(temperature_value)
        total_temperature += temperature
        record_count += 1

        if (
            max_temperature_row is None
            or temperature > float(max_temperature_row["온도"])
        ):
            max_temperature_row = row

        if temperature > THRESHOLD:
            exceeded.append(row)

print(f"기준값({THRESHOLD}도) 초과 기록:")
if exceeded:
    for row in exceeded:
        difference = float(row["온도"]) - THRESHOLD
        danger_label = " [위험]" if float(row["온도"]) >= 60 else ""
        print(f'{row["시간"]}: {row["온도"]}도 ({difference:+.1f}도){danger_label}')
else:
    print("없음")

print(f"초과 횟수: {len(exceeded)}회")
if max_temperature_row is not None:
    print(
        f'최고 온도: {max_temperature_row["시간"]} '
        f'{float(max_temperature_row["온도"]):.1f}도'
    )
    print(f"평균 온도: {total_temperature / record_count:.1f}도")

print(f"건너뛴 기록: {skipped_count}건")
