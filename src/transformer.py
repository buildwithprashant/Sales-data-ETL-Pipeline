import pandas as pd
from datetime import datetime
from src.logger import logger

class DataTransformer:
    """Transform and clean sales data"""
    
    def __init__(self):
        self.logger = logger
        self.transformation_report = {}
    
    def remove_duplicates(self, df, subset=None):
        """
        Remove duplicate records
        
        Args:
            df (pd.DataFrame): Input dataframe
            subset (list): Columns to check for duplicates
            
        Returns:
            pd.DataFrame: Dataframe without duplicates
        """
        try:
            initial_count = len(df)
            df = df.drop_duplicates(subset=subset)
            removed = initial_count - len(df)
            self.logger.info(f"Removed {removed} duplicate records")
            return df
        except Exception as e:
            self.logger.error(f"Error removing duplicates: {str(e)}")
            return df
    
    def handle_missing_values(self, df, strategy='drop'):
        """
        Handle missing values
        
        Args:
            df (pd.DataFrame): Input dataframe
            strategy (str): 'drop' or 'fill'
            
        Returns:
            pd.DataFrame: Dataframe with handled missing values
        """
        try:
            missing_count = df.isnull().sum().sum()
            
            if strategy == 'drop':
                df = df.dropna()
                self.logger.info(f"Dropped {missing_count} rows with missing values")
            elif strategy == 'fill':
                numeric_cols = df.select_dtypes(include=['number']).columns
                df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].mean())
                df = df.fillna(method='ffill').fillna(method='bfill')
                self.logger.info(f"Filled {missing_count} missing values")
            
            return df
        except Exception as e:
            self.logger.error(f"Error handling missing values: {str(e)}")
            return df
    
    def normalize_columns(self, df):
        """
        Normalize column names and data types
        
        Args:
            df (pd.DataFrame): Input dataframe
            
        Returns:
            pd.DataFrame: Normalized dataframe
        """
        try:
            # Normalize column names
            df.columns = df.columns.str.lower().str.strip().str.replace(' ', '_')
            
            # Convert to appropriate data types
            for col in df.columns:
                if 'date' in col.lower() or 'time' in col.lower():
                    try:
                        df[col] = pd.to_datetime(df[col])
                    except:
                        pass
                elif 'amount' in col.lower() or 'price' in col.lower() or 'quantity' in col.lower():
                    try:
                        df[col] = pd.to_numeric(df[col])
                    except:
                        pass
            
            self.logger.info("Columns normalized successfully")
            return df
        except Exception as e:
            self.logger.error(f"Error normalizing columns: {str(e)}")
            return df
    
    def remove_outliers(self, df, columns, threshold=3):
        """
        Remove outliers using z-score method
        
        Args:
            df (pd.DataFrame): Input dataframe
            columns (list): Columns to check for outliers
            threshold (float): Z-score threshold
            
        Returns:
            pd.DataFrame: Dataframe without outliers
        """
        try:
            from scipy import stats
            initial_count = len(df)
            
            for col in columns:
                if col in df.columns:
                    z_scores = abs(stats.zscore(df[col].fillna(df[col].mean())))
                    df = df[z_scores < threshold]
            
            removed = initial_count - len(df)
            self.logger.info(f"Removed {removed} outlier records")
            return df
        except Exception as e:
            self.logger.error(f"Error removing outliers: {str(e)}")
            return df
    
    def create_calculated_fields(self, df):
        """
        Create new calculated fields
        
        Args:
            df (pd.DataFrame): Input dataframe
            
        Returns:
            pd.DataFrame: Dataframe with new fields
        """
        try:
            if 'quantity' in df.columns and 'unit_price' in df.columns:
                df['total_amount'] = df['quantity'] * df['unit_price']
            
            if 'transaction_date' in df.columns:
                df['transaction_date'] = pd.to_datetime(df['transaction_date'])
                df['year'] = df['transaction_date'].dt.year
                df['month'] = df['transaction_date'].dt.month
                df['quarter'] = df['transaction_date'].dt.quarter
            
            self.logger.info("Calculated fields created")
            return df
        except Exception as e:
            self.logger.error(f"Error creating calculated fields: {str(e)}")
            return df
    
    def validate_data(self, df):
        """
        Validate data quality
        
        Args:
            df (pd.DataFrame): Input dataframe
            
        Returns:
            dict: Validation report
        """
        try:
            report = {
                'total_records': len(df),
                'total_columns': len(df.columns),
                'missing_values': df.isnull().sum().to_dict(),
                'duplicates': df.duplicated().sum(),
                'data_types': df.dtypes.to_dict()
            }
            
            self.logger.info(f"Data validation report: {report}")
            return report
        except Exception as e:
            self.logger.error(f"Error validating data: {str(e)}")
            return {}
    
    def transform(self, df):
        """
        Apply all transformation steps
        
        Args:
            df (pd.DataFrame): Raw input dataframe
            
        Returns:
            pd.DataFrame: Transformed dataframe
        """
        try:
            self.logger.info("Starting data transformation")
            
            df = self.normalize_columns(df)
            df = self.handle_missing_values(df, strategy='drop')
            df = self.remove_duplicates(df)
            df = self.create_calculated_fields(df)
            df = self.remove_outliers(df, ['total_amount'] if 'total_amount' in df.columns else [])
            
            self.logger.info("Data transformation completed")
            return df
        except Exception as e:
            self.logger.error(f"Error in transformation: {str(e)}")
            return df
