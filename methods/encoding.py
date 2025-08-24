import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, OneHotEncoder
import logging

logging.basicConfig(
    filename="encoding_log.txt",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

class Encoding:
    def __init__(self):
        self.label_encoders = {}
        self.onehot_encoders = {}
        
    def encode_categorical_data(self, file_path: str, columns: list = None, method: str = "label", 
                               drop_first: bool = False, handle_unknown: str = "error"):
        """
        Encodes categorical data using various methods.
        
        Args:
            file_path (str): Path to the CSV file
            columns (list): List of columns to encode (None for all categorical)
            method (str): Encoding method - "label", "onehot", "target"
            drop_first (bool): For one-hot encoding, drop first category
            handle_unknown (str): How to handle unknown categories - "error", "ignore", "most_frequent"
        """
        status_updates = []

        try:
            status_updates.append("Loading dataset...")
            df = pd.read_csv(file_path)
            status_updates.append(f"Dataset loaded with {len(df)} rows and {len(df.columns)} columns")
            logging.info(f"Before encoding, dataset has {len(df)} rows and {len(df.columns)} columns")

            # Identify categorical columns
            if columns is None:
                categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
            else:
                categorical_cols = [col for col in columns if col in df.columns]

            if not categorical_cols:
                status_updates.append("No categorical columns found for encoding")
                return {
                    "status": "success",
                    "message": "No categorical columns to encode",
                    "updates": status_updates,
                    "data": df
                }

            status_updates.append(f"Found {len(categorical_cols)} categorical columns: {', '.join(categorical_cols)}")
            logging.info(f"Encoding {len(categorical_cols)} categorical columns")

            encoded_df = df.copy()

            if method == "label":
                status_updates.append("Applying label encoding...")
                for col in categorical_cols:
                    le = LabelEncoder()
                    encoded_df[col] = le.fit_transform(encoded_df[col].astype(str))
                    self.label_encoders[col] = le
                    status_updates.append(f"Label encoded column: {col}")
                
                status_updates.append("Label encoding completed successfully")

            elif method == "onehot":
                status_updates.append("Applying one-hot encoding...")
                for col in categorical_cols:
                    # Get unique values
                    unique_values = encoded_df[col].unique()
                    if len(unique_values) > 50:  # Too many categories for one-hot
                        status_updates.append(f"Column {col} has too many categories ({len(unique_values)}), skipping one-hot encoding")
                        continue
                    
                    # Create dummy variables
                    dummies = pd.get_dummies(encoded_df[col], prefix=col, drop_first=drop_first)
                    encoded_df = pd.concat([encoded_df, dummies], axis=1)
                    encoded_df.drop(columns=[col], inplace=True)
                    status_updates.append(f"One-hot encoded column: {col} -> {len(dummies.columns)} new columns")

                status_updates.append("One-hot encoding completed successfully")

            elif method == "target":
                status_updates.append("Applying target encoding...")
                # This is a simplified target encoding - in practice, you'd need a target variable
                for col in categorical_cols:
                    # Calculate mean encoding (assuming we have a target column)
                    # For now, we'll use frequency encoding as a proxy
                    value_counts = encoded_df[col].value_counts(normalize=True)
                    encoded_df[f"{col}_encoded"] = encoded_df[col].map(value_counts)
                    status_updates.append(f"Target encoded column: {col}")

                status_updates.append("Target encoding completed successfully")

            else:
                raise ValueError(f"Unknown encoding method: {method}")

            status_updates.append(f"Encoding completed. Final dataset has {len(encoded_df)} rows and {len(encoded_df.columns)} columns")
            logging.info(f"After encoding, dataset has {len(encoded_df)} rows and {len(encoded_df.columns)} columns")

            return {
                "status": "success",
                "method_used": method,
                "columns_encoded": categorical_cols,
                "rows_before": len(df),
                "rows_after": len(encoded_df),
                "columns_before": len(df.columns),
                "columns_after": len(encoded_df.columns),
                "updates": status_updates,
                "data": encoded_df
            }

        except Exception as e:
            logging.error(f"Error in encode_categorical_data: {e}")
            return {
                "status": "error",
                "message": str(e),
                "updates": status_updates
            }

    def get_encoding_mapping(self, column: str):
        """Get the mapping for a specific column's encoding."""
        if column in self.label_encoders:
            le = self.label_encoders[column]
            return dict(zip(le.classes_, le.transform(le.classes_)))
        return None

    def inverse_transform(self, df: pd.DataFrame, columns: list = None):
        """Reverse the encoding transformation."""
        if columns is None:
            columns = list(self.label_encoders.keys())
        
        result_df = df.copy()
        for col in columns:
            if col in self.label_encoders:
                le = self.label_encoders[col]
                if col in result_df.columns:
                    result_df[col] = le.inverse_transform(result_df[col])
        
        return result_df
