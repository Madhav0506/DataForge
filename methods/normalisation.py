import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler, Normalizer
import logging

logging.basicConfig(
    filename="normalisation_log.txt",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

class Normalisation:
    def __init__(self):
        self.scalers = {}
        
    def normalize_data(self, file_path: str, columns: list = None, method: str = "standard", 
                      feature_range: tuple = (0, 1), with_mean: bool = True, with_std: bool = True):
        """
        Normalizes numerical data using various methods.
        
        Args:
            file_path (str): Path to the CSV file
            columns (list): List of numerical columns to normalize (None for all numerical)
            method (str): Normalization method - "standard", "minmax", "robust", "normalize"
            feature_range (tuple): Range for min-max scaling (min, max)
            with_mean (bool): For standard scaling, center the data
            with_std (bool): For standard scaling, scale to unit variance
        """
        status_updates = []

        try:
            status_updates.append("Loading dataset...")
            df = pd.read_csv(file_path)
            status_updates.append(f"Dataset loaded with {len(df)} rows and {len(df.columns)} columns")
            logging.info(f"Before normalization, dataset has {len(df)} rows and {len(df.columns)} columns")

            # Identify numerical columns
            if columns is None:
                numerical_cols = df.select_dtypes(include=['number']).columns.tolist()
            else:
                numerical_cols = [col for col in columns if col in df.columns and df[col].dtype in ['int64', 'float64']]

            if not numerical_cols:
                status_updates.append("No numerical columns found for normalization")
                return {
                    "status": "success",
                    "message": "No numerical columns to normalize",
                    "updates": status_updates,
                    "data": df
                }

            status_updates.append(f"Found {len(numerical_cols)} numerical columns: {', '.join(numerical_cols)}")
            logging.info(f"Normalizing {len(numerical_cols)} numerical columns")

            normalized_df = df.copy()

            if method == "standard":
                status_updates.append("Applying standard scaling...")
                scaler = StandardScaler(with_mean=with_mean, with_std=with_std)
                normalized_df[numerical_cols] = scaler.fit_transform(normalized_df[numerical_cols])
                self.scalers['standard'] = scaler
                status_updates.append("Standard scaling completed")

            elif method == "minmax":
                status_updates.append("Applying min-max scaling...")
                scaler = MinMaxScaler(feature_range=feature_range)
                normalized_df[numerical_cols] = scaler.fit_transform(normalized_df[numerical_cols])
                self.scalers['minmax'] = scaler
                status_updates.append(f"Min-max scaling completed (range: {feature_range})")

            elif method == "robust":
                status_updates.append("Applying robust scaling...")
                scaler = RobustScaler()
                normalized_df[numerical_cols] = scaler.fit_transform(normalized_df[numerical_cols])
                self.scalers['robust'] = scaler
                status_updates.append("Robust scaling completed")

            elif method == "normalize":
                status_updates.append("Applying normalization...")
                scaler = Normalizer()
                normalized_df[numerical_cols] = scaler.fit_transform(normalized_df[numerical_cols])
                self.scalers['normalize'] = scaler
                status_updates.append("Normalization completed")

            else:
                raise ValueError(f"Unknown normalization method: {method}")

            # Add statistics about the transformation
            for col in numerical_cols:
                original_stats = df[col].describe()
                normalized_stats = normalized_df[col].describe()
                status_updates.append(f"Column {col}: mean {original_stats['mean']:.2f} -> {normalized_stats['mean']:.2f}, "
                                   f"std {original_stats['std']:.2f} -> {normalized_stats['std']:.2f}")

            status_updates.append(f"Normalization completed. Final dataset has {len(normalized_df)} rows and {len(normalized_df.columns)} columns")
            logging.info(f"After normalization, dataset has {len(normalized_df)} rows and {len(normalized_df.columns)} columns")

            return {
                "status": "success",
                "method_used": method,
                "columns_normalized": numerical_cols,
                "rows_before": len(df),
                "rows_after": len(normalized_df),
                "columns_before": len(df.columns),
                "columns_after": len(normalized_df.columns),
                "updates": status_updates,
                "data": normalized_df
            }

        except Exception as e:
            logging.error(f"Error in normalize_data: {e}")
            return {
                "status": "error",
                "message": str(e),
                "updates": status_updates
            }

    def inverse_transform(self, df: pd.DataFrame, columns: list = None, method: str = "standard"):
        """Reverse the normalization transformation."""
        if method not in self.scalers:
            raise ValueError(f"No scaler found for method: {method}")
        
        scaler = self.scalers[method]
        if columns is None:
            columns = df.select_dtypes(include=['number']).columns.tolist()
        
        result_df = df.copy()
        result_df[columns] = scaler.inverse_transform(result_df[columns])
        return result_df

    def get_scaling_statistics(self, df: pd.DataFrame, columns: list = None):
        """Get statistics about the data before and after scaling."""
        if columns is None:
            columns = df.select_dtypes(include=['number']).columns.tolist()
        
        stats = {}
        for col in columns:
            if col in df.columns:
                stats[col] = {
                    'mean': df[col].mean(),
                    'std': df[col].std(),
                    'min': df[col].min(),
                    'max': df[col].max(),
                    'q25': df[col].quantile(0.25),
                    'q75': df[col].quantile(0.75),
                    'skewness': df[col].skew(),
                    'kurtosis': df[col].kurtosis()
                }
        
        return stats

    def detect_outliers(self, df: pd.DataFrame, columns: list = None, method: str = "iqr", threshold: float = 1.5):
        """Detect outliers in numerical columns."""
        if columns is None:
            columns = df.select_dtypes(include=['number']).columns.tolist()
        
        outliers = {}
        for col in columns:
            if col in df.columns:
                if method == "iqr":
                    Q1 = df[col].quantile(0.25)
                    Q3 = df[col].quantile(0.75)
                    IQR = Q3 - Q1
                    lower_bound = Q1 - threshold * IQR
                    upper_bound = Q3 + threshold * IQR
                    outliers[col] = df[(df[col] < lower_bound) | (df[col] > upper_bound)][col]
                
                elif method == "zscore":
                    z_scores = np.abs((df[col] - df[col].mean()) / df[col].std())
                    outliers[col] = df[z_scores > threshold][col]
        
        return outliers
