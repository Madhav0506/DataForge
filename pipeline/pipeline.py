import pandas as pd
import os
import json
import logging
import sys
from datetime import datetime

# Add the methods directory to the Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
methods_dir = os.path.join(os.path.dirname(current_dir), 'methods')
sys.path.append(methods_dir)

# Import the methods
from methods.missingValues import MissingValues
from methods.duplicate import Duplicate
from methods.encoding import Encoding
from methods.spellingFix import TypoFix
from methods.normalisation import Normalisation

# Configure logging
log_file = os.path.join(current_dir, "pipeline_log.txt")
logging.basicConfig(
    filename=log_file,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    filemode='a'
)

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
        
        current_data_path = file_path
        
        try:
            logging.info(f"Starting pipeline for file: {file_path}")
            
            # Run missing values handling
            if operations.get("missing_values", {}).get("enabled", False):
                logging.info("Running missing values operation...")
                result = self._handle_missing_values(current_data_path, operations["missing_values"])
                pipeline_results["operations"].append({"missing_values": result})
                if result["status"] == "success":
                    current_data_path = self._save_intermediate_result(result["data"], "missing_values")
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
                result = self._handle_duplicates(current_data_path, operations["duplicates"])
                pipeline_results["operations"].append({"duplicates": result})
                if result["status"] == "success":
                    current_data_path = self._save_intermediate_result(result["data"], "duplicates")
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
                result = self._handle_encoding(current_data_path, operations["encoding"])
                pipeline_results["operations"].append({"encoding": result})
                if result["status"] == "success":
                    current_data_path = self._save_intermediate_result(result["data"], "encoding")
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
                result = self._handle_typo_fix(current_data_path, operations["typo_fix"])
                pipeline_results["operations"].append({"typo_fix": result})
                if result["status"] == "success":
                    current_data_path = self._save_intermediate_result(result["data"], "typo_fix")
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
                result = self._handle_normalization(current_data_path, operations["normalization"])
                pipeline_results["operations"].append({"normalization": result})
                if result["status"] == "success":
                    current_data_path = self._save_intermediate_result(result["data"], "normalization")
                    logging.info("Normalization operation completed successfully")
                else:
                    error_msg = f"Normalization failed: {result.get('message', 'Unknown error')}"
                    logging.error(error_msg)
                    pipeline_results["errors"].append(error_msg)
                    pipeline_results["status"] = "error"
                    return pipeline_results
            
            # Load final data
            try:
                final_df = pd.read_csv(current_data_path)
                pipeline_results["final_data_shape"] = final_df.shape
                logging.info(f"Final data shape: {final_df.shape}")
            except Exception as e:
                error_msg = f"Failed to load final data: {str(e)}"
                logging.error(error_msg)
                pipeline_results["errors"].append(error_msg)
                pipeline_results["status"] = "error"
                return pipeline_results
            
            # Save final result
            if output_path:
                try:
                    final_df.to_csv(output_path, index=False)
                    pipeline_results["output_path"] = output_path
                    logging.info(f"Final data saved to: {output_path}")
                except Exception as e:
                    error_msg = f"Failed to save final data: {str(e)}"
                    logging.error(error_msg)
                    pipeline_results["errors"].append(error_msg)
                    # Don't return error here, pipeline still succeeded
            
            pipeline_results["end_time"] = datetime.now().isoformat()
            
            # Clean up intermediate files
            self._cleanup_intermediate_files()
            
            logging.info(f"Pipeline completed successfully. Final shape: {final_df.shape}")
            return pipeline_results
            
        except Exception as e:
            error_msg = f"Pipeline failed with unexpected error: {str(e)}"
            logging.error(error_msg)
            pipeline_results["status"] = "error"
            pipeline_results["errors"].append(error_msg)
            pipeline_results["end_time"] = datetime.now().isoformat()
            return pipeline_results
    
    def _handle_missing_values(self, file_path: str, config: dict):
        """Handle missing values operation."""
        try:
            strategy = config.get("strategy", "drop_rows")
            threshold = config.get("threshold", 0.5)
            
            return self.missing_values_handler.fix_missing_values(
                file_path=file_path,
                strategy=strategy,
                threshold=threshold
            )
        except Exception as e:
            logging.error(f"Error in _handle_missing_values: {e}")
            return {"status": "error", "message": str(e)}
    
    def _handle_duplicates(self, file_path: str, config: dict):
        """Handle duplicate removal operation."""
        try:
            return self.duplicate_handler.fix_duplicate(file_path=file_path)
        except Exception as e:
            logging.error(f"Error in _handle_duplicates: {e}")
            return {"status": "error", "message": str(e)}
    
    def _handle_encoding(self, file_path: str, config: dict):
        """Handle encoding operation."""
        try:
            method = config.get("method", "label")
            columns = config.get("columns", None)
            drop_first = config.get("drop_first", False)
            
            return self.encoding_handler.encode_categorical_data(
                file_path=file_path,
                columns=columns,
                method=method,
                drop_first=drop_first
            )
        except Exception as e:
            logging.error(f"Error in _handle_encoding: {e}")
            return {"status": "error", "message": str(e)}
    
    def _handle_typo_fix(self, file_path: str, config: dict):
        """Handle typo correction operation."""
        try:
            method = config.get("method", "common_typos")
            columns = config.get("columns", None)
            similarity_threshold = config.get("similarity_threshold", 80)
            custom_dict = config.get("custom_dict", None)
            
            return self.typo_handler.fix_typos(
                file_path=file_path,
                columns=columns,
                method=method,
                similarity_threshold=similarity_threshold,
                custom_dict=custom_dict
            )
        except Exception as e:
            logging.error(f"Error in _handle_typo_fix: {e}")
            return {"status": "error", "message": str(e)}
    
    def _handle_normalization(self, file_path: str, config: dict):
        """Handle normalization operation."""
        try:
            method = config.get("method", "standard")
            columns = config.get("columns", None)
            feature_range = config.get("feature_range", (0, 1))
            with_mean = config.get("with_mean", True)
            with_std = config.get("with_std", True)
            
            return self.normalization_handler.normalize_data(
                file_path=file_path,
                columns=columns,
                method=method,
                feature_range=feature_range,
                with_mean=with_mean,
                with_std=with_std
            )
        except Exception as e:
            logging.error(f"Error in _handle_normalization: {e}")
            return {"status": "error", "message": str(e)}
    
    def _save_intermediate_result(self, df: pd.DataFrame, operation_name: str):
        """Save intermediate result to temporary file."""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            temp_path = f"temp_{operation_name}_{timestamp}.csv"
            df.to_csv(temp_path, index=False)
            logging.info(f"Saved intermediate result for {operation_name} to {temp_path}")
            return temp_path
        except Exception as e:
            error_msg = f"Failed to save intermediate result for {operation_name}: {e}"
            logging.error(error_msg)
            raise Exception(error_msg)
    
    def _cleanup_intermediate_files(self):
        """Clean up temporary intermediate files."""
        try:
            for file in os.listdir("."):
                if file.startswith("temp_") and file.endswith(".csv"):
                    try:
                        os.remove(file)
                        logging.info(f"Cleaned up temporary file: {file}")
                    except Exception as e:
                        logging.warning(f"Failed to remove temporary file {file}: {e}")
        except Exception as e:
            logging.warning(f"Error during cleanup: {e}")
    
    def get_dataset_info(self, file_path: str):
        """Get basic information about the dataset."""
        try:
            df = pd.read_csv(file_path)
            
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
                        if pd.isna(val) or abs(val) == float('inf'):
                            cleaned_row[col] = None
                        else:
                            cleaned_row[col] = val
                    else:
                        cleaned_row[col] = val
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