import pandas as pd
import numpy as np
import os
import json
import logging
import sys
import math
from datetime import datetime

# Import the methods (fixed import paths)
from methods.missingValues import MissingValues
from methods.duplicate import Duplicate
from methods.encoding import Encoding
from methods.spellingFix import TypoFix
from methods.normalisation import Normalisation

# Configure logging
current_dir = os.path.dirname(os.path.abspath(__file__))
log_file = os.path.join(current_dir, "pipeline_log.txt")
logging.basicConfig(
    filename=log_file,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    filemode='a'
)

def sanitize_for_json(obj):
    """
    Recursively sanitize data to make it JSON-compliant.
    Handles NaN, infinity, and other problematic values.
    """
    if isinstance(obj, dict):
        return {key: sanitize_for_json(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [sanitize_for_json(item) for item in obj]
    elif isinstance(obj, (np.integer, int)):
        return int(obj)
    elif isinstance(obj, (np.floating, float)):
        if math.isnan(obj) or math.isinf(obj):
            return None  # Convert NaN/inf to null
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return sanitize_for_json(obj.tolist())
    elif pd.isna(obj):
        return None
    elif hasattr(obj, 'item'):  # numpy scalars
        return sanitize_for_json(obj.item())
    else:
        return obj

def clean_dataframe_for_processing(df):
    """
    Clean a DataFrame to ensure it can be processed and saved properly.
    """
    cleaned_df = df.copy()
    
    # Replace inf and -inf with NaN, then handle appropriately
    numeric_cols = cleaned_df.select_dtypes(include=[np.number]).columns
    
    for col in numeric_cols:
        # Replace infinite values with NaN
        cleaned_df[col] = cleaned_df[col].replace([np.inf, -np.inf], np.nan)
        
        # Fill remaining NaN with column median, or 0 if all NaN
        if cleaned_df[col].isnull().all():
            cleaned_df[col] = 0
        else:
            median_val = cleaned_df[col].median()
            if pd.isna(median_val):
                cleaned_df[col] = cleaned_df[col].fillna(0)
            else:
                cleaned_df[col] = cleaned_df[col].fillna(median_val)
    
    # Handle non-numeric columns
    non_numeric_cols = cleaned_df.select_dtypes(exclude=[np.number]).columns
    for col in non_numeric_cols:
        cleaned_df[col] = cleaned_df[col].fillna('')
    
    return cleaned_df

class DataCleaningPipeline:
    def __init__(self):
        self.missing_values_handler = MissingValues()
        self.duplicate_handler = Duplicate()
        self.encoding_handler = Encoding()
        self.typo_handler = TypoFix()
        self.normalization_handler = Normalisation()
        self.current_file_path = None
        self.cleaning_history = []
        
    def run_pipeline(self, file_path: str, operations: dict, output_path: str = None):
        """
        Run the complete data cleaning pipeline.
        
        Args:
            file_path (str): Path to the input CSV file
            operations (dict): Dictionary specifying which operations to run and their parameters
            output_path (str): Path to save the cleaned data (optional)
        """
        self.current_file_path = file_path
        pipeline_results = {
            "status": "success",
            "start_time": datetime.now().isoformat(),
            "operations": [],
            "final_data_shape": None,
            "total_processing_time": None,
            "errors": []
        }
        
        try:
            logging.info(f"Starting pipeline for file: {file_path}")
            
            # Load initial data once
            try:
                current_df = pd.read_csv(file_path)
                current_df = clean_dataframe_for_processing(current_df)  # Clean on load
                logging.info(f"Loaded initial dataset: {current_df.shape}")
            except Exception as e:
                error_msg = f"Failed to load input file: {str(e)}"
                logging.error(error_msg)
                pipeline_results["errors"].append(error_msg)
                pipeline_results["status"] = "error"
                return pipeline_results
            
            # Run missing values handling
            if operations.get("missing_values", {}).get("enabled", False):
                logging.info("Running missing values operation...")
                result = self._handle_missing_values(current_df, operations["missing_values"])
                
                # Sanitize result for JSON compliance
                sanitized_result = self._sanitize_operation_result(result)
                pipeline_results["operations"].append({"missing_values": sanitized_result})
                
                if result["status"] == "success":
                    current_df = result["data"]
                    current_df = clean_dataframe_for_processing(current_df)  # Clean after operation
                    logging.info("Missing values operation completed successfully")
                else:
                    error_msg = f"Missing values operation failed: {result.get('message', 'Unknown error')}"
                    logging.error(error_msg)
                    pipeline_results["errors"].append(error_msg)
                    pipeline_results["status"] = "error"
                    return pipeline_results
            
            # Run duplicate removal
            if operations.get("duplicates", {}).get("enabled", False):
                logging.info("Running duplicates removal operation...")
                result = self._handle_duplicates(current_df, operations["duplicates"])
                
                # Sanitize result for JSON compliance
                sanitized_result = self._sanitize_operation_result(result)
                pipeline_results["operations"].append({"duplicates": sanitized_result})
                
                if result["status"] == "success":
                    current_df = result["data"]
                    current_df = clean_dataframe_for_processing(current_df)  # Clean after operation
                    logging.info("Duplicates removal operation completed successfully")
                else:
                    error_msg = f"Duplicate removal failed: {result.get('message', 'Unknown error')}"
                    logging.error(error_msg)
                    pipeline_results["errors"].append(error_msg)
                    pipeline_results["status"] = "error"
                    return pipeline_results
            
            # Run encoding
            if operations.get("encoding", {}).get("enabled", False):
                logging.info("Running encoding operation...")
                result = self._handle_encoding(current_df, operations["encoding"])
                
                # Sanitize result for JSON compliance
                sanitized_result = self._sanitize_operation_result(result)
                pipeline_results["operations"].append({"encoding": sanitized_result})
                
                if result["status"] == "success":
                    current_df = result["data"]
                    current_df = clean_dataframe_for_processing(current_df)  # Clean after operation
                    logging.info("Encoding operation completed successfully")
                else:
                    error_msg = f"Encoding failed: {result.get('message', 'Unknown error')}"
                    logging.error(error_msg)
                    pipeline_results["errors"].append(error_msg)
                    pipeline_results["status"] = "error"
                    return pipeline_results
            
            # Run typo correction
            if operations.get("typo_fix", {}).get("enabled", False):
                logging.info("Running typo fix operation...")
                result = self._handle_typo_fix(current_df, operations["typo_fix"])
                
                # Sanitize result for JSON compliance
                sanitized_result = self._sanitize_operation_result(result)
                pipeline_results["operations"].append({"typo_fix": sanitized_result})
                
                if result["status"] == "success":
                    current_df = result["data"]
                    current_df = clean_dataframe_for_processing(current_df)  # Clean after operation
                    logging.info("Typo fix operation completed successfully")
                else:
                    error_msg = f"Typo correction failed: {result.get('message', 'Unknown error')}"
                    logging.error(error_msg)
                    pipeline_results["errors"].append(error_msg)
                    pipeline_results["status"] = "error"
                    return pipeline_results
            
            # Run normalization
            if operations.get("normalization", {}).get("enabled", False):
                logging.info("Running normalization operation...")
                result = self._handle_normalization(current_df, operations["normalization"])
                
                # Sanitize result for JSON compliance
                sanitized_result = self._sanitize_operation_result(result)
                pipeline_results["operations"].append({"normalization": sanitized_result})
                
                if result["status"] == "success":
                    current_df = result["data"]
                    current_df = clean_dataframe_for_processing(current_df)  # Clean after operation
                    logging.info("Normalization operation completed successfully")
                else:
                    error_msg = f"Normalization failed: {result.get('message', 'Unknown error')}"
                    logging.error(error_msg)
                    pipeline_results["errors"].append(error_msg)
                    pipeline_results["status"] = "error"
                    return pipeline_results
            
            # Set final data shape
            pipeline_results["final_data_shape"] = [int(current_df.shape[0]), int(current_df.shape[1])]
            logging.info(f"Final data shape: {current_df.shape}")
            
            # Save final result if output path provided
            if output_path:
                try:
                    # Final cleaning before save
                    final_df = clean_dataframe_for_processing(current_df)
                    final_df.to_csv(output_path, index=False)
                    pipeline_results["output_path"] = output_path
                    pipeline_results["data_saved"] = True
                    logging.info(f"Final data saved to: {output_path}")
                except Exception as e:
                    error_msg = f"Failed to save final data: {str(e)}"
                    logging.error(error_msg)
                    pipeline_results["errors"].append(error_msg)
                    # Don't return error here, pipeline still succeeded
            
            pipeline_results["end_time"] = datetime.now().isoformat()
            
            # Calculate processing time
            try:
                start_time = datetime.fromisoformat(pipeline_results["start_time"])
                end_time = datetime.fromisoformat(pipeline_results["end_time"])
                processing_time = (end_time - start_time).total_seconds()
                pipeline_results["total_processing_time"] = processing_time
            except Exception:
                pipeline_results["total_processing_time"] = None
            
            logging.info(f"Pipeline completed successfully. Final shape: {current_df.shape}")
            return pipeline_results
            
        except Exception as e:
            error_msg = f"Pipeline failed with unexpected error: {str(e)}"
            logging.error(error_msg)
            pipeline_results["status"] = "error"
            pipeline_results["errors"].append(error_msg)
            pipeline_results["end_time"] = datetime.now().isoformat()
            return pipeline_results
    
    def _sanitize_operation_result(self, result):
        """Sanitize operation result by removing DataFrame and cleaning data."""
        sanitized = result.copy()
        
        # Remove DataFrame from result
        if 'data' in sanitized:
            del sanitized['data']
        
        # Sanitize all other values
        return sanitize_for_json(sanitized)
    
    def _handle_missing_values(self, df: pd.DataFrame, config: dict):
        """Handle missing values operation."""
        try:
            strategy = config.get("strategy", "drop_rows")
            threshold = config.get("threshold", 0.5)
            
            return self.missing_values_handler.fix_missing_values(
                df=df,
                strategy=strategy,
                threshold=threshold
            )
        except Exception as e:
            logging.error(f"Error in _handle_missing_values: {e}")
            return {"status": "error", "message": str(e)}
    
    def _handle_duplicates(self, df: pd.DataFrame, config: dict):
        """Handle duplicate removal operation."""
        try:
            return self.duplicate_handler.fix_duplicate(df=df)
        except Exception as e:
            logging.error(f"Error in _handle_duplicates: {e}")
            return {"status": "error", "message": str(e)}
    
    def _handle_encoding(self, df: pd.DataFrame, config: dict):
        """Handle encoding operation."""
        try:
            method = config.get("method", "label")
            columns = config.get("columns", None)
            drop_first = config.get("drop_first", False)
            
            return self.encoding_handler.encode_categorical_data(
                df=df,
                columns=columns,
                method=method,
                drop_first=drop_first
            )
        except Exception as e:
            logging.error(f"Error in _handle_encoding: {e}")
            return {"status": "error", "message": str(e)}
    
    def _handle_typo_fix(self, df: pd.DataFrame, config: dict):
        """Handle typo correction operation."""
        try:
            method = config.get("method", "common_typos")
            columns = config.get("columns", None)
            similarity_threshold = config.get("similarity_threshold", 80)
            custom_dict = config.get("custom_dict", None)
            
            return self.typo_handler.fix_typos(
                df=df,
                columns=columns,
                method=method,
                similarity_threshold=similarity_threshold,
                custom_dict=custom_dict
            )
        except Exception as e:
            logging.error(f"Error in _handle_typo_fix: {e}")
            return {"status": "error", "message": str(e)}
    
    def _handle_normalization(self, df: pd.DataFrame, config: dict):
        """Handle normalization operation."""
        try:
            method = config.get("method", "standard")
            columns = config.get("columns", None)
            feature_range = config.get("feature_range", (0, 1))
            with_mean = config.get("with_mean", True)
            with_std = config.get("with_std", True)
            
            return self.normalization_handler.normalize_data(
                df=df,
                columns=columns,
                method=method,
                feature_range=feature_range,
                with_mean=with_mean,
                with_std=with_std
            )
        except Exception as e:
            logging.error(f"Error in _handle_normalization: {e}")
            return {"status": "error", "message": str(e)}
    
    def _handle_duplicates(self, df: pd.DataFrame, config: dict):
        """Handle duplicate removal operation."""
        try:
            return self.duplicate_handler.fix_duplicate(df=df)
        except Exception as e:
            logging.error(f"Error in _handle_duplicates: {e}")
            return {"status": "error", "message": str(e)}
    
    def _handle_encoding(self, df: pd.DataFrame, config: dict):
        """Handle encoding operation."""
        try:
            method = config.get("method", "label")
            columns = config.get("columns", None)
            drop_first = config.get("drop_first", False)
            
            return self.encoding_handler.encode_categorical_data(
                df=df,
                columns=columns,
                method=method,
                drop_first=drop_first
            )
        except Exception as e:
            logging.error(f"Error in _handle_encoding: {e}")
            return {"status": "error", "message": str(e)}
    
    def _handle_typo_fix(self, df: pd.DataFrame, config: dict):
        """Handle typo correction operation."""
        try:
            method = config.get("method", "common_typos")
            columns = config.get("columns", None)
            similarity_threshold = config.get("similarity_threshold", 80)
            custom_dict = config.get("custom_dict", None)
            
            return self.typo_handler.fix_typos(
                df=df,
                columns=columns,
                method=method,
                similarity_threshold=similarity_threshold,
                custom_dict=custom_dict
            )
        except Exception as e:
            logging.error(f"Error in _handle_typo_fix: {e}")
            return {"status": "error", "message": str(e)}
    
    def _handle_normalization(self, df: pd.DataFrame, config: dict):
        """Handle normalization operation."""
        try:
            method = config.get("method", "standard")
            columns = config.get("columns", None)
            feature_range = config.get("feature_range", (0, 1))
            with_mean = config.get("with_mean", True)
            with_std = config.get("with_std", True)
            
            return self.normalization_handler.normalize_data(
                df=df,
                columns=columns,
                method=method,
                feature_range=feature_range,
                with_mean=with_mean,
                with_std=with_std
            )
        except Exception as e:
            logging.error(f"Error in _handle_normalization: {e}")
            return {"status": "error", "message": str(e)}
    
    def get_dataset_info(self, file_path: str):
        """Get basic information about the dataset."""
        try:
            df = pd.read_csv(file_path)
            
            # Clean the DataFrame first to handle problematic values
            df = clean_dataframe_for_processing(df)
            
            # Convert pandas types to JSON-serializable types
            dtypes_dict = {}
            for col, dtype in df.dtypes.items():
                dtypes_dict[str(col)] = str(dtype)
            
            missing_values_dict = {}
            for col, count in df.isnull().sum().items():
                missing_values_dict[str(col)] = int(count)
            
            # Clean sample data to ensure JSON serialization
            sample_data = df.head(5).to_dict('records')
            cleaned_sample_data = []
            for row in sample_data:
                cleaned_row = {}
                for col, val in row.items():
                    if isinstance(val, (int, float)):
                        if pd.isna(val) or math.isinf(val) or math.isnan(val):
                            cleaned_row[col] = None
                        else:
                            cleaned_row[col] = val
                    elif pd.isna(val):
                        cleaned_row[col] = None
                    else:
                        cleaned_row[col] = str(val)
                cleaned_sample_data.append(cleaned_row)
            
            info = {
                "shape": [int(df.shape[0]), int(df.shape[1])],
                "columns": [str(col) for col in df.columns.tolist()],
                "dtypes": dtypes_dict,
                "missing_values": missing_values_dict,
                "duplicates": int(df.duplicated().sum()),
                "memory_usage": int(df.memory_usage(deep=True).sum()),
                "sample_data": cleaned_sample_data
            }
            return {"status": "success", "info": info}
        except Exception as e:
            logging.error(f"Error in get_dataset_info: {e}")
            return {"status": "error", "message": str(e)}
    
    def validate_operations(self, operations: dict):
        """Validate the operations configuration."""
        valid_operations = ["missing_values", "duplicates", "encoding", "typo_fix", "normalization"]
        errors = []
        
        for op_name, op_config in operations.items():
            if op_name not in valid_operations:
                errors.append(f"Unknown operation: {op_name}")
                continue
            
            if not isinstance(op_config, dict):
                errors.append(f"Operation {op_name} must be a dictionary")
                continue
            
            if not op_config.get("enabled", False):
                continue
            
            # Validate specific operation parameters
            if op_name == "missing_values":
                strategy = op_config.get("strategy", "drop_rows")
                valid_strategies = ["drop_rows", "drop_rows_threshold", "drop_columns", 
                                  "drop_columns_threshold", "fill_mean", "fill_median", 
                                  "fill_mode", "forward_fill", "backward_fill"]
                if strategy not in valid_strategies:
                    errors.append(f"Invalid missing values strategy: {strategy}")
                
                threshold = op_config.get("threshold", 0.5)
                if not isinstance(threshold, (int, float)) or threshold < 0 or threshold > 1:
                    errors.append(f"Invalid threshold for missing values: {threshold} (must be 0.0-1.0)")
            
            elif op_name == "encoding":
                method = op_config.get("method", "label")
                valid_methods = ["label", "onehot", "target"]
                if method not in valid_methods:
                    errors.append(f"Invalid encoding method: {method}")
            
            elif op_name == "typo_fix":
                method = op_config.get("method", "common_typos")
                valid_methods = ["common_typos", "fuzzy_match", "spell_check"]
                if method not in valid_methods:
                    errors.append(f"Invalid typo fix method: {method}")
                
                threshold = op_config.get("similarity_threshold", 80)
                if not isinstance(threshold, (int, float)) or threshold < 0 or threshold > 100:
                    errors.append(f"Invalid similarity threshold for typo fix: {threshold} (must be 0-100)")
            
            elif op_name == "normalization":
                method = op_config.get("method", "standard")
                valid_methods = ["standard", "minmax", "robust", "normalize"]
                if method not in valid_methods:
                    errors.append(f"Invalid normalization method: {method}")
        
        return {"valid": len(errors) == 0, "errors": errors}