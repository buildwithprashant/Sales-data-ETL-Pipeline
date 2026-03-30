import os
import pandas as pd
from data_transformer import DataTransformer
from data_loader import DataLoader

class ETLPipeline:
    def __init__(self, csv_directory, database_url):
        self.csv_directory = csv_directory
        self.database_url = database_url
        self.transformer = DataTransformer()
        self.loader = DataLoader(database_url)

    def extract(self):
        dataframes = []
        try:
            for filename in os.listdir(self.csv_directory):
                if filename.endswith('.csv'):
                    df = pd.read_csv(os.path.join(self.csv_directory, filename))
                    dataframes.append(df)
            return dataframes
        except Exception as e:
            print(f'Error during extraction: {e}')
            return None

    def transform(self, dataframes):
        try:
            transformed_data = [self.transformer.transform(df) for df in dataframes]
            return transformed_data
        except Exception as e:
            print(f'Error during transformation: {e}')
            return None

    def load(self, transformed_data):
        try:
            for data in transformed_data:
                self.loader.load(data)
            print('Data loaded successfully.')
        except Exception as e:
            print(f'Error during loading: {e}')

    def run(self):
        dataframes = self.extract()
        if dataframes:
            transformed_data = self.transform(dataframes)
            if transformed_data:
                self.load(transformed_data)
            else:
                print('No data to load after transformation.')
        else:
            print('No data extracted.')


if __name__ == '__main__':
    pipeline = ETLPipeline(csv_directory='path/to/csv', database_url='your_database_url')
    pipeline.run()