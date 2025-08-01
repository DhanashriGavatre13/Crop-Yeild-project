import pandas as pd
from sklearn.preprocessing import OneHotEncoder

def preprocess_data(filepath):
    try:
        # Load the dataset
        df = pd.read_csv(filepath)
    except FileNotFoundError:
        raise FileNotFoundError(f"The file at {filepath} was not found.")
    except Exception as e:
        raise Exception(f"An error occurred while reading the file: {e}")

    # Drop rows with missing values
    df = df.dropna()

    # Separate features (X) and target (y)
    if 'Yield' not in df.columns:
        raise ValueError("The dataset must contain a 'Yield' column.")
    X = df.drop('Yield', axis=1)
    y = df['Yield']

    # Identify categorical columns
    categorical_cols = X.select_dtypes(include='object').columns
    if not categorical_cols.empty:
        encoder = OneHotEncoder(sparse_output=False, drop='first')
        encoded = encoder.fit_transform(X[categorical_cols])
        encoded_df = pd.DataFrame(encoded, columns=encoder.get_feature_names_out(categorical_cols))
        X = X.drop(categorical_cols, axis=1)
        X = pd.concat([X.reset_index(drop=True), encoded_df], axis=1)

    return X, y, encoder  # Return the encoder for use during prediction