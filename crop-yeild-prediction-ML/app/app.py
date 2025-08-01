from flask import Flask, request, jsonify
import numpy as np
import pickle

app = Flask(__name__)

# Load your model (adjust the path if necessary)
model = pickle.load(open('model.pkl', 'rb'))

@app.route('/predict', methods=['POST'])
def predict():
    try:
        # Parse incoming JSON data
        data = request.get_json()
        
        # Extract the data from the incoming JSON request
        temperature = data['temperature']
        rainfall = data['rainfall']
        humidity = data['humidity']
        soil_type = data['soil_type']
        
        # Encode soil type (one-hot encoding example)
        if soil_type == 'Sandy':
            soil_type_encoded = [1, 0, 0]
        elif soil_type == 'Clayey':
            soil_type_encoded = [0, 1, 0]
        else:  # Loamy
            soil_type_encoded = [0, 0, 1]

        # Prepare the feature array for prediction
        features = np.array([temperature, rainfall, humidity] + soil_type_encoded).reshape(1, -1)

        # Get the raw prediction from the model
        prediction = model.predict(features)  # This should return an array

        # Debugging: Print the raw prediction
        print("Raw Prediction:", prediction)

        # If model prediction is in array form, get the first value
        predicted_value = prediction[0]  # Prediction is often a list/array

        # Debugging: Print the predicted value
        print("Predicted Value:", predicted_value)

        # Return the prediction as a JSON response
        return jsonify({'prediction': predicted_value})

    except Exception as e:
        # Catch and return errors if any occur
        print("Error:", str(e))
        return jsonify({'error': str(e)})

if __name__ == "__main__":
    app.run(debug=True)
