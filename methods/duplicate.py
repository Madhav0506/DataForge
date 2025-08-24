import pandas as pd
import logging

logging.basicConfig(
    filename="duplicate_log.txt",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

class Duplicate:
    def fix_duplicate(self, file_path: str):
        """Cleans duplicates and returns result + status updates."""
        status_updates = []

        try:
            status_updates.append("Loading dataset...")
            df = pd.read_csv(file_path)
            status_updates.append(f"Dataset loaded with {len(df)} rows")
            logging.info(f"Before cleaning, dataset has {len(df)} rows")

            duplicate_no = df.duplicated().sum()
            status_updates.append(f"Found {duplicate_no} duplicate rows")
            logging.info(f"Found {duplicate_no} duplicate rows")

            cleaned_df = df.drop_duplicates()
            status_updates.append(f"After cleaning, dataset has {len(cleaned_df)} rows")
            logging.info(f"After cleaning, dataset has {len(cleaned_df)} rows")



            return  {
                "status": "success",
                "duplicate_count": duplicate_no,
                "rows_before": len(df),
                "rows_after": len(cleaned_df),
                "updates": status_updates,
                "data": cleaned_df
            }

        except Exception as e:
            logging.error(f"Error in fix_duplicate: {e}")
            return {
                "status": "error",
                "message": str(e),
                "updates": status_updates
            }
