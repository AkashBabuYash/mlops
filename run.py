import pandas as pd
import numpy as np
import yaml
import json
import logging
import time


def main():
    start_time = time.time()

    
    input_path = "data.csv"
    config_path = "config.yaml"
    output_path = "metrics.json"
    log_file = "run.log"

   
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )
    logging.info("Job started")

    try:
     
        with open(config_path, "r") as f:
            config = yaml.safe_load(f)

        if not all(k in config for k in ["seed", "window", "version"]):
            raise ValueError("Invalid config file")

        seed = config["seed"]
        window = config["window"]
        version = config["version"]

        np.random.seed(seed)
        logging.info(f"Config loaded: {config}")

   
        # Read raw file
        df = pd.read_csv(input_path, header=None)

        # Extract header
        header = df.iloc[0].values[0]

        # Split header into columns
        columns = header.split(",")

        # Reload dataset properly
        df = pd.read_csv(input_path, skiprows=1, names=columns)

        # Clean column names
        df.columns = [col.strip().lower() for col in df.columns]

        print("DEBUG Columns:", df.columns.tolist())

        if df.empty:
            raise ValueError("Dataset is empty")

        if "close" not in df.columns:
            raise ValueError(f"Missing 'close' column. Found: {df.columns.tolist()}")

        logging.info(f"Rows loaded: {len(df)}")

        df["rolling_mean"] = df["close"].rolling(window=window).mean()

       
        df["signal"] = (df["close"] > df["rolling_mean"]).astype(int)

     
        rows_processed = len(df)
        signal_rate = df["signal"].mean()

        latency_ms = int((time.time() - start_time) * 1000)

        metrics = {
            "version": version,
            "rows_processed": rows_processed,
            "metric": "signal_rate",
            "value": float(signal_rate),
            "latency_ms": latency_ms,
            "seed": seed,
            "status": "success"
        }

        logging.info(f"Metrics: {metrics}")

    except Exception as e:
        metrics = {
            "version": "v1",
            "status": "error",
            "error_message": str(e)
        }
        logging.error(str(e))

  
    with open(output_path, "w") as f:
        json.dump(metrics, f, indent=4)

    logging.info("Job finished")

    print(json.dumps(metrics, indent=4))


if __name__ == "__main__":
    main()