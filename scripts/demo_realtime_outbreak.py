"""Simulate a random burst of synthetic cases through the project's CDC pipeline."""

import random
import subprocess
import sys
import time
from pathlib import Path
from uuid import uuid4


PROJECT_DIR = Path(__file__).resolve().parents[1]
CITIES = ("Hà Nội", "Hải Phòng", "Huế", "Đà Nẵng", "TP. Hồ Chí Minh", "Cần Thơ")
MYSQL = 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql --default-character-set=utf8mb4 -N -uroot "$MYSQL_DATABASE"'
POSTGRES = 'psql -X -v ON_ERROR_STOP=1 -At -U "$POSTGRES_USER" -d "$POSTGRES_DB"'


def run_sql(service, command, sql):
    return subprocess.check_output(
        ["docker", "compose", "exec", "-T", service, "sh", "-c", command],
        input=sql,
        encoding="utf-8",
        cwd=PROJECT_DIR,
        timeout=15,
    ).strip()


def insert_cases(city, case_count):
    batch_id = uuid4().hex
    case_ids = [f"outbreak_{batch_id}_{index}" for index in range(1, case_count + 1)]
    rows = ",\n".join(
        f"('{case_id}', 'Outbreak Demo {index}', 1962, 'M', '{city}', 'VNM', "
        "'CONFIRMED_COVID', 'Diabetes', DATE(UTC_TIMESTAMP() + INTERVAL 7 HOUR))"
        for index, case_id in enumerate(case_ids, start=1)
    )
    case_ids_sql = ", ".join(f"'{case_id}'" for case_id in case_ids)
    result = run_sql("mysql-oltp", MYSQL, f"""
        INSERT INTO patients (
            citizen_hash, full_name, birth_year, gender, province,
            country_code, health_status, comorbidity, reported_date
        ) VALUES {rows};
        SELECT patient_id FROM patients WHERE citizen_hash IN ({case_ids_sql});
    """)
    return [int(patient_id) for patient_id in result.splitlines()]


def main():
    city = random.choice(CITIES)
    case_count = random.randint(1, 50)
    latest_alert = int(run_sql("postgres-dwh", POSTGRES, """
        SELECT COALESCE(MAX(alert_id), 0) FROM dwh.vw_realtime_anomalies;
    """))

    patient_ids = insert_cases(city, case_count)
    if len(patient_ids) != case_count:
        print(f"Tìm thấy {len(patient_ids)}/{case_count} hồ sơ trong MySQL.", file=sys.stderr)
        return 1
    print(f"Đã thêm {case_count} ca giả lập tại {city} vào MySQL.", flush=True)

    patient_ids_sql = ", ".join(str(patient_id) for patient_id in patient_ids)
    deadline = time.monotonic() + 30
    while True:
        synced = int(run_sql("postgres-dwh", POSTGRES, f"""
            SELECT COUNT(*) FROM dwh.dim_patient
            WHERE patient_id IN ({patient_ids_sql}) AND NOT is_placeholder;
        """))
        if synced == case_count or time.monotonic() >= deadline:
            break
        time.sleep(2)

    print(f"CDC đã đồng bộ {synced}/{case_count} ca vào kho dữ liệu.")
    if synced != case_count:
        print("Hết thời gian chờ đồng bộ. Kiểm tra log cdc-consumer.", file=sys.stderr)
        return 1

    alert = run_sql("postgres-dwh", POSTGRES, f"""
        SELECT alert_id, confirmed_count, severity_vi, z_score
        FROM dwh.vw_realtime_anomalies
        WHERE alert_id > {latest_alert} AND province = '{city}'
        ORDER BY alert_id DESC LIMIT 1;
    """)
    if alert:
        alert_id, count_at_alert, severity, z_score = alert.split("|")
        print(f"Cảnh báo #{alert_id} tại {city}: {severity}, {count_at_alert} ca lúc phát, Z-score {z_score}.")
    else:
        print(f"Đợt mô phỏng đã đồng bộ. Chưa có cảnh báo mới tại {city}.")
    print("Superset: http://localhost:8089/superset/dashboard/covid19-cdc-patients-vaccination/")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, subprocess.SubprocessError, ValueError) as error:
        print(f"Không thể hoàn tất demo: {error}", file=sys.stderr)
        sys.exit(1)
