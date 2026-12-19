import csv

THRESHOLD = 58
BAR_BASE_TEMPERATURE = 45

with open("sensor_log.csv", newline="", encoding="utf-8") as file:
    records = list(csv.DictReader(file))

temperatures = [float(record["온도"]) for record in records]
record_count = len(records)

print("창원 1공장 온도 상황실")

if record_count:
    average_temperature = sum(temperatures) / record_count
    highest_index = temperatures.index(max(temperatures))
    highest_temperature = temperatures[highest_index]
    highest_time = records[highest_index]["시간"]
    exceeded_count = sum(temperature > THRESHOLD for temperature in temperatures)

    print(f"기록 수: {record_count}건")
    print(f"평균 온도: {average_temperature:.1f}도")
    print(f"가장 높은 온도: {highest_temperature:.1f}도 ({highest_time})")
    print(f"기준값({THRESHOLD}도) 초과 횟수: {exceeded_count}회")
else:
    print("기록 수: 0건")
    print("평균 온도: 기록 없음")
    print("가장 높은 온도: 기록 없음")
    print(f"기준값({THRESHOLD}도) 초과 횟수: 0회")

print("시간 온도 막대:")
for record in sorted(records, key=lambda item: item["시간"]):
    temperature = float(record["온도"])
    bar_length = max(0, int(temperature) - BAR_BASE_TEMPERATURE)
    alert_label = " 경보" if temperature > THRESHOLD else ""
    print(f'{record["시간"]} {temperature:.1f}도 {"■" * bar_length}{alert_label}')
