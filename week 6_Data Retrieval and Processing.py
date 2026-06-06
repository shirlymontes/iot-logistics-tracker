import numpy as np
import pandas as pd
from web3 import Web3
 
GANACHE_URL      = "http://127.0.0.1:7545"
CONTRACT_ADDRESS = "0xYourRemixDeployedContractAddress" 
 
ABI = [
    {
        "inputs": [],
        "name": "getTotalRecords",
        "outputs": [{"name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [{"name": "index", "type": "uint256"}],
        "name": "getRecord",
        "outputs": [
            {"name": "timestamp", "type": "uint256"},
            {"name": "deviceId",  "type": "string"},
            {"name": "dataType",  "type": "string"},
            {"name": "dataValue", "type": "string"}
        ],
        "stateMutability": "view",
        "type": "function"
    }
]
 
web3 = Web3(Web3.HTTPProvider(GANACHE_URL))
if not web3.is_connected():
    raise ConnectionError("Cannot reach Ganache — ensure it is running.")
print("Connected to Ganache")
 
contract = web3.eth.contract(
    address=Web3.to_checksum_address(CONTRACT_ADDRESS),
    abi=ABI
)
 
total_records = contract.functions.getTotalRecords().call()
print(f" Fetching {total_records} records from blockchain …")
 
raw_data = []
for i in range(total_records):
    rec = contract.functions.getRecord(i).call()
    raw_data.append({
        "timestamp": rec[0],
        "device_id": rec[1],
        "data_type": rec[2],
        "data_value": rec[3],
    })
 
df = pd.DataFrame(raw_data)
print(f" Done. Shape: {df.shape}")
 
df["timestamp"] = pd.to_datetime(df["timestamp"], unit="s")
 
df["numeric_value"] = (
    df["data_value"]
    .str.extract(r"(\d+\.?\d*)")
    .astype(float)
)
missing_before = df.isnull().sum().sum()
 
if missing_before > 0:
    print(f"\n Missing values found: {missing_before}")
    # For numeric_value: use column mean; for other columns: fill with 0 / "unknown"
    df["numeric_value"].fillna(df["numeric_value"].mean(), inplace=True)
    df.fillna(0, inplace=True)
    print("   Filled with column mean / 0.")
else:
    print("\n No missing values found.")
 
print("\nCleaned data (first 10 rows):")
print(df.head(10).to_string(index=False))
 
print("\nData types:")
print(df.dtypes)
 
print("\nBasic statistics:")
print(df["numeric_value"].describe().round(2))
 
OUTPUT_FILE = "cleaned_iot_data.csv"
df.to_csv(OUTPUT_FILE, index=False)
print(f"\n Cleaned IoT data saved as '{OUTPUT_FILE}'")