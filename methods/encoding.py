import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
import logging
import os

# Create logs directory if it doesn't exist
log_dir = os.path.dirname(os.path.abspath(__file__))
log_file = os.path.join(log_dir, "encoding_log.txt")

logging.basicConfig(
    filename=log_file,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    filemode='a'
)

class Encoding:
    def __init__(self):
        self.label_encoders = {}
        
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

            # Identify categorical columns (object and category dtypes)
            if columns is None:
                categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
            else:
                categorical_cols = [col for col in columns if col in df.columns and df[col].dtype in ['object', 'category']]

            if not categorical_cols:
                status_updates.append("No categorical columns found for encoding")
                return {
                    "status": "success",
                    "message": "No categorical columns to encode",
                    "updates": status_updates,
                    "method_used": method,
                    "columns_encoded": [],
                    "rows_before": len(df),
                    "rows_after": len(df),
                    "columns_before": len(df.columns),
                    "columns_after": len(df.columns),
                    "data": df
                }

            status_updates.append(f"Found {len(categorical_cols)} categorical columns: {', '.join(categorical_cols)}")
            logging.info(f"Encoding {len(categorical_cols)} categorical columns")

            encoded_df = df.copy()

            if method == "label":
                status_updates.append("Applying label encoding...")
                for col in categorical_cols:
                    try:
                        # Handle missing values by filling with a placeholder
                        encoded_df[col] = encoded_df[col].fillna('__MISSING__')
                        
                        le = LabelEncoder()
                        encoded_df[col] = le.fit_transform(encoded_df[col].astype(str))
                        self.label_encoders[col] = le
                        status_updates.append(f"Label encoded column: {col}")
                    except Exception as e:
                        status_updates.append(f"Failed to encode column {col}: {str(e)}")
                        continue
                
                status_updates.append("Label encoding completed successfully")

            elif method == "onehot":
                status_updates.append("Applying one-hot encoding...")
                columns_to_encode = []
                
                for col in categorical_cols:
                    # Check number of unique values
                    unique_count = encoded_df[col].nunique()
                    if unique_count > 50:  # Too many categories for one-hot
                        status_updates.append(f"Column {col} has too many categories ({unique_count}), skipping")
                        continue
                    columns_to_encode.append(col)
                
                if columns_to_encode:
                    # Use pandas get_dummies for one-hot encoding
                    dummies = pd.get_dummies(encoded_df[columns_to_encode], 
                                           prefix=columns_to_encode, 
                                           drop_first=drop_first,
                                           dummy_na=True)  # Handle NaN values
                    
                    # Remove original categorical columns and add dummy columns
                    encoded_df = encoded_df.drop(columns=columns_to_encode)
                    encoded_df = pd.concat([encoded_df, dummies], axis=1)
                    
                    status_updates.append(f"One-hot encoded {len(columns_to_encode)} columns -> {len(dummies.columns)} new columns")
                
                status_updates.append("One-hot encoding completed successfully")

            elif method == "target":
                status_updates.append("Applying target encoding (using frequency encoding)...")
                # Since we don't have a target variable, use frequency encoding
                for col in categorical_cols:
                    try:
                        # Calculate frequency encoding
                        value_counts = encoded_df[col].value_counts(normalize=True, dropna=False)
                        encoded_df[f"{col}_encoded"] = encoded_df[col].map(value_counts)
                        
                        # Fill any missing mappings with 0
                        encoded_df[f"{col}_encoded"] = encoded_df[f"{col}_encoded"].fillna(0)
                        
                        status_updates.append(f"Target encoded column: {col}")
                    except Exception as e:
                        status_updates.append(f"Failed to target encode column {col}: {str(e)}")
                        continue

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
            error_msg = f"Error in encode_categorical_data: {e}"
            logging.error(error_msg)
            status_updates.append(f"Error: {error_msg}")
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
                    try:
                        result_df[col] = le.inverse_transform(result_df[col])
                    except Exception as e:
                        logging.warning(f"Could not inverse transform column {col}: {e}")
        
        return result_df