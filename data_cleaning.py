import pandas as pd
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def validate_and_clean_data(file_path):
    try:
        # Load the dataset
        df = pd.read_csv(file_path)
        logging.info("Dataset loaded successfully")

        # Validate data types
        logging.info("Validating data types...")
        # Add your data type validation logic here

        # Handle missing values
        logging.info("Handling missing values...")
        df.fillna(method='ffill', inplace=True)  # Forward fill as an example

        # Remove duplicates
        logging.info("Removing duplicates...")
        df.drop_duplicates(inplace=True)

        # Save the cleaned dataset
        cleaned_file_path = file_path.replace(".csv", "_cleaned.csv")
        df.to_csv(cleaned_file_path, index=False)
        logging.info(f"Cleaned dataset saved to {cleaned_file_path}")

    except Exception as e:
        logging.error(f"Error processing the dataset: {e}")

if __name__ == "__main__":
    # Replace 'your_dataset.csv' with the actual path to your dataset
    validate_and_clean_data('/c:/Users/ART/Documents/fyp/project/your_dataset.csv')
