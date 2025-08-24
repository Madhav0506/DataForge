import pandas as pd
import logging
import re
from difflib import SequenceMatcher
from collections import Counter

logging.basicConfig(
    filename="typo_fix_log.txt",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

class TypoFix:
    def __init__(self):
        # Common typos dictionary - you can expand this
        self.common_typos = {
            'teh': 'the',
            'adn': 'and',
            'thier': 'their',
            'recieve': 'receive',
            'seperate': 'separate',
            'definately': 'definitely',
            'occured': 'occurred',
            'begining': 'beginning',
            'untill': 'until',
            'mispelled': 'misspelled',
            'accomodate': 'accommodate',
            'embarass': 'embarrass',
            'goverment': 'government',
            'liesure': 'leisure',
            'maintainance': 'maintenance',
            'necesary': 'necessary',
            'occassion': 'occasion',
            'posession': 'possession',
            'priviledge': 'privilege',
            'recomend': 'recommend'
        }
    
    def fix_typos(self, file_path: str, columns: list = None, method: str = "common_typos", 
                  similarity_threshold: int = 80, custom_dict: dict = None):
        """
        Fix typos in text columns using various methods.
        
        Args:
            file_path (str): Path to the CSV file
            columns (list): List of columns to check for typos (None for all text columns)
            method (str): Method to use - "common_typos", "fuzzy_match", "spell_check"
            similarity_threshold (int): Threshold for fuzzy matching (0-100)
            custom_dict (dict): Custom typo dictionary for replacements
        """
        status_updates = []

        try:
            status_updates.append("Loading dataset...")
            df = pd.read_csv(file_path)
            status_updates.append(f"Dataset loaded with {len(df)} rows and {len(df.columns)} columns")
            logging.info(f"Before typo fix, dataset has {len(df)} rows and {len(df.columns)} columns")

            # Identify text columns
            if columns is None:
                text_cols = df.select_dtypes(include=['object']).columns.tolist()
            else:
                text_cols = [col for col in columns if col in df.columns and df[col].dtype == 'object']

            if not text_cols:
                status_updates.append("No text columns found for typo correction")
                return {
                    "status": "success",
                    "message": "No text columns to process for typos",
                    "updates": status_updates,
                    "data": df
                }

            status_updates.append(f"Found {len(text_cols)} text columns: {', '.join(text_cols)}")
            logging.info(f"Processing {len(text_cols)} text columns for typos")

            cleaned_df = df.copy()
            total_corrections = 0

            if method == "common_typos":
                status_updates.append("Applying common typo corrections...")
                typo_dict = self.common_typos.copy()
                
                if custom_dict:
                    typo_dict.update(custom_dict)
                    status_updates.append(f"Added {len(custom_dict)} custom typo corrections")

                for col in text_cols:
                    col_corrections = 0
                    for idx, cell_value in enumerate(cleaned_df[col]):
                        if pd.isna(cell_value):
                            continue
                        
                        original_value = str(cell_value)
                        corrected_value = original_value
                        
                        # Apply word-level corrections
                        words = re.findall(r'\b\w+\b', original_value.lower())
                        for word in words:
                            if word in typo_dict:
                                corrected_value = re.sub(r'\b' + re.escape(word) + r'\b', 
                                                       typo_dict[word], corrected_value, flags=re.IGNORECASE)
                                col_corrections += 1
                        
                        if corrected_value != original_value:
                            cleaned_df.loc[idx, col] = corrected_value
                    
                    if col_corrections > 0:
                        status_updates.append(f"Column {col}: Fixed {col_corrections} typos")
                        total_corrections += col_corrections

            elif method == "fuzzy_match":
                status_updates.append("Applying fuzzy matching corrections...")
                
                for col in text_cols:
                    col_corrections = 0
                    # Get all unique values in the column
                    unique_values = cleaned_df[col].dropna().unique()
                    
                    if len(unique_values) < 2:
                        continue
                    
                    # Find similar strings that might be typos
                    corrections_map = {}
                    value_counts = cleaned_df[col].value_counts()
                    
                    for i, val1 in enumerate(unique_values):
                        if pd.isna(val1):
                            continue
                        val1_str = str(val1).lower().strip()
                        
                        for j, val2 in enumerate(unique_values[i+1:], i+1):
                            if pd.isna(val2):
                                continue
                            val2_str = str(val2).lower().strip()
                            
                            similarity = SequenceMatcher(None, val1_str, val2_str).ratio() * 100
                            
                            if similarity >= similarity_threshold:
                                # Choose the more frequent value as the correct one
                                if value_counts[val1] > value_counts[val2]:
                                    corrections_map[val2] = val1
                                else:
                                    corrections_map[val1] = val2
                    
                    # Apply corrections
                    for old_val, new_val in corrections_map.items():
                        mask = cleaned_df[col] == old_val
                        cleaned_df.loc[mask, col] = new_val
                        corrections_count = mask.sum()
                        col_corrections += corrections_count
                    
                    if col_corrections > 0:
                        status_updates.append(f"Column {col}: Fixed {col_corrections} fuzzy matches")
                        total_corrections += col_corrections

            elif method == "spell_check":
                status_updates.append("Applying basic spell checking...")
                
                # This is a simplified spell check - in production you'd use a library like pyspellchecker
                for col in text_cols:
                    col_corrections = 0
                    
                    # Basic spell check using word frequency
                    all_words = []
                    for val in cleaned_df[col].dropna():
                        words = re.findall(r'\b\w+\b', str(val).lower())
                        all_words.extend(words)
                    
                    if not all_words:
                        continue
                    
                    word_freq = Counter(all_words)
                    common_words = set([word for word, freq in word_freq.most_common(100)])
                    
                    for idx, cell_value in enumerate(cleaned_df[col]):
                        if pd.isna(cell_value):
                            continue
                        
                        original_value = str(cell_value)
                        corrected_value = original_value
                        
                        words = re.findall(r'\b\w+\b', original_value.lower())
                        for word in words:
                            if word not in common_words and len(word) > 3:
                                # Find the most similar word from common words
                                best_match = None
                                best_similarity = 0
                                
                                for common_word in common_words:
                                    if abs(len(word) - len(common_word)) <= 2:
                                        sim = SequenceMatcher(None, word, common_word).ratio() * 100
                                        if sim > best_similarity and sim >= similarity_threshold:
                                            best_similarity = sim
                                            best_match = common_word
                                
                                if best_match:
                                    corrected_value = re.sub(r'\b' + re.escape(word) + r'\b', 
                                                           best_match, corrected_value, flags=re.IGNORECASE)
                                    col_corrections += 1
                        
                        if corrected_value != original_value:
                            cleaned_df.loc[idx, col] = corrected_value
                    
                    if col_corrections > 0:
                        status_updates.append(f"Column {col}: Fixed {col_corrections} spelling errors")
                        total_corrections += col_corrections

            else:
                raise ValueError(f"Unknown typo fix method: {method}")

            status_updates.append(f"Typo correction completed. Total corrections made: {total_corrections}")
            status_updates.append(f"Final dataset has {len(cleaned_df)} rows and {len(cleaned_df.columns)} columns")
            logging.info(f"After typo fix, dataset has {len(cleaned_df)} rows and {len(cleaned_df.columns)} columns")

            return {
                "status": "success",
                "method_used": method,
                "columns_processed": text_cols,
                "total_corrections": int(total_corrections),
                "rows_before": len(df),
                "rows_after": len(cleaned_df),
                "columns_before": len(df.columns),
                "columns_after": len(cleaned_df.columns),
                "updates": status_updates,
                "data": cleaned_df
            }

        except Exception as e:
            logging.error(f"Error in fix_typos: {e}")
            return {
                "status": "error",
                "message": str(e),
                "updates": status_updates
            }

    def add_custom_typos(self, typo_dict: dict):
        """Add custom typos to the common typos dictionary."""
        self.common_typos.update(typo_dict)

    def get_typo_statistics(self, df: pd.DataFrame, columns: list = None):
        """Get statistics about potential typos in the dataset."""
        if columns is None:
            columns = df.select_dtypes(include=['object']).columns.tolist()
        
        stats = {}
        for col in columns:
            if col in df.columns:
                values = df[col].dropna()
                unique_count = values.nunique()
                total_count = len(values)
                
                # Calculate potential typo indicators
                avg_length = values.astype(str).str.len().mean()
                length_variance = values.astype(str).str.len().var()
                
                stats[col] = {
                    'unique_values': int(unique_count),
                    'total_values': int(total_count),
                    'uniqueness_ratio': unique_count / total_count if total_count > 0 else 0,
                    'avg_length': float(avg_length) if not pd.isna(avg_length) else 0,
                    'length_variance': float(length_variance) if not pd.isna(length_variance) else 0
                }
        
        return stats