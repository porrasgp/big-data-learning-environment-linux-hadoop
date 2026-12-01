import os
import shutil

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, regexp_extract, trim, upper

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECTS_DIR = os.path.dirname(os.path.dirname(BASE_DIR))
HDFS_AVAILABLE = shutil.which("hdfs") is not None

INPUT_PATH = os.environ.get(
    "HOSPITAL_INPUT",
    "hdfs:///user/hdoop/hospital/input/hospital_covid_data.csv"
    if HDFS_AVAILABLE
    else os.path.join(
        PROJECTS_DIR,
        "Prediccion-Estancia-Hospitalaria-LOS-Python",
        "Data",
        "hospital_covid_data.csv",
    ),
)
DATABASE = "hospital_db"
TABLE = "covid_cleaned"

spark = (
    SparkSession.builder
    .appName("Hospital ETL")
    .enableHiveSupport()
    .getOrCreate()
)

spark.sql(f"CREATE DATABASE IF NOT EXISTS {DATABASE}")

raw_df = spark.read.csv(
    INPUT_PATH,
    header=True,
    inferSchema=True
)

df = (
    raw_df
    .withColumnRenamed("Available Extra Rooms in Hospital", "available_extra_rooms_in_hospital")
    .withColumnRenamed("Department", "department")
    .withColumnRenamed("Ward_Facility_Code", "ward_facility_code")
    .withColumnRenamed("doctor_name", "doctor_name")
    .withColumnRenamed("staff_available", "staff_available")
    .withColumnRenamed("patientid", "patient_id")
    .withColumnRenamed("Age", "age")
    .withColumnRenamed("gender", "gender")
    .withColumnRenamed("Type of Admission", "type_of_admission")
    .withColumnRenamed("Severity of Illness", "severity_of_illness")
    .withColumnRenamed("health_conditions", "health_conditions")
    .withColumnRenamed("Visitors with Patient", "visitors_with_patient")
    .withColumnRenamed("Insurance", "insurance")
    .withColumnRenamed("Admission_Deposit", "admission_deposit")
    .withColumnRenamed("Stay (in days)", "stay_in_days")
)

clean_df = (
    df
    .withColumn("age", regexp_extract(col("age").cast("string"), r"(\d+)", 1).cast("int"))
    .withColumn("available_extra_rooms_in_hospital", col("available_extra_rooms_in_hospital").cast("int"))
    .withColumn("staff_available", col("staff_available").cast("int"))
    .withColumn("visitors_with_patient", col("visitors_with_patient").cast("int"))
    .withColumn("admission_deposit", col("admission_deposit").cast("double"))
    .withColumn("stay_in_days", col("stay_in_days").cast("double"))
    .withColumn("patient_id", trim(col("patient_id").cast("string")))
    .dropDuplicates()
    .na.drop(subset=["patient_id", "stay_in_days"])
    .na.fill(
        "Unknown",
        subset=[
            "department",
            "ward_facility_code",
            "doctor_name",
            "gender",
            "type_of_admission",
            "severity_of_illness",
            "health_conditions",
            "insurance",
        ],
    )
    .na.fill(
        0,
        subset=[
            "available_extra_rooms_in_hospital",
            "staff_available",
            "age",
            "visitors_with_patient",
            "admission_deposit",
        ],
    )
    .withColumn("department", upper(col("department")))
    .select(
        "available_extra_rooms_in_hospital",
        "department",
        "ward_facility_code",
        "doctor_name",
        "staff_available",
        "patient_id",
        "age",
        "gender",
        "type_of_admission",
        "severity_of_illness",
        "health_conditions",
        "visitors_with_patient",
        "insurance",
        "admission_deposit",
        "stay_in_days",
    )
)

clean_df.write.mode("overwrite").saveAsTable(f"{DATABASE}.{TABLE}")

spark.stop()
