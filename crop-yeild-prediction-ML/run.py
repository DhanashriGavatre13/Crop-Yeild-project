from flask import Flask, render_template, request, redirect, url_for, jsonify, flash, session
from flask import Flask, render_template, abort
from src.data_preprocessing import preprocess_data
from src.fetchingData import messageData
from src.fetchingData import fetchUserData
from src.train_model import train
from src.evaluate_model import evaluate
import csv
import os

app = Flask(__name__, template_folder='app/templates', static_folder='app/static')
app.secret_key = 'your_secret_key_here'  # Required for session and flash messages

# Preprocess the data and train the model
X, y, encoder = preprocess_data("data/crop_yield_dataset.csv")
X_test, y_test, model = train(X, y)

# Home route
@app.route('/')
def home():
    return render_template('index.html')

# Login route
@app.route('/login')
def login():
    return render_template('login.html')

# Route to handle form submission from login
@app.route('/login', methods=['POST'])
def login_post():
    username = request.form.get('username')
    password = request.form.get('password')
    # Add login validation logic here if needed
    return redirect(url_for('user_dashboard'))

@app.route('/user_dashboard')
def user_dashboard():
    return render_template('user_dashboard.html')


# Prediction page
@app.route('/demo')
def demo():
    return render_template('demo.html')
@app.route('/predict', methods=['POST'])
def predict():
    data = request.get_json()
    temperature = data.get('temperature')
    rainfall = data.get('rainfall')
    humidity = data.get('humidity')
    soil_type = data.get('soil_type')

    if not all([temperature, rainfall, humidity, soil_type]):
        return jsonify({"error": "Missing input fields"}), 400

    soil_types = encoder.categories_[0]
    soil_type_encoded = [1 if soil == soil_type else 0 for soil in soil_types[1:]]
    input_features = [float(temperature), float(rainfall), float(humidity)] + soil_type_encoded

    prediction = model.predict([input_features])[0]

    # Save to CSV
    file_path = os.path.abspath('data/prediction_history.csv')
    file_exists = os.path.isfile(file_path)
    with open(file_path, 'a', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['Temperature', 'Rainfall', 'Humidity', 'Soil Type', 'Prediction']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerow({
            'Temperature': temperature,
            'Rainfall': rainfall,
            'Humidity': humidity,
            'Soil Type': soil_type,
            'Prediction': prediction
        })

    return jsonify({"prediction": prediction})
@app.route('/view_prediction')
def view_prediction():
    file_path = os.path.abspath('data/prediction_history.csv')
    predictions = []
    if os.path.exists(file_path):
        with open(file_path, newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            predictions = list(reader)
    return render_template('view_prediction.html', predictions=predictions)



# Contact page
@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        message = request.form['message']
        print(f"Contact Message from {name} ({email}): {message}")
        return render_template('contact.html', message_sent=True)
    return render_template('contact.html')

@app.route('/submit-question', methods=['POST'])
def submit_question():
    name = request.form['name']
    email = request.form['email']
    question = request.form['question']

    file_exists = os.path.isfile('faq_submissions.csv')

    with open('faq_submissions.csv', 'a', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['Name', 'Email', 'Question']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        if not file_exists:
            writer.writeheader()

        writer.writerow({'Name': name, 'Email': email, 'Question': question})

    return redirect(url_for('faq'))  # Redirect to FAQ page after submission


@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')

        print(f"Received: {username}, {email}, {password}")

        try:
            file_path = os.path.abspath('data/userData.csv')
            print("Writing to:", file_path)

            file_exists = os.path.isfile(file_path)


            with open(file_path, 'a', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['username', 'email', 'password']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

                if not file_exists:
                    writer.writeheader()

                writer.writerow({'username': username, 'email': email, 'password': password})

            flash("Registered successfully!")
            return redirect(url_for('login'))

        except Exception as e:
            print("Error:", e)
            flash("Error saving data.")

    return render_template('register.html')



@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    print(f"Request Method: {request.method}")  # Debug line to check request method
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        # Correct credentials comparison (strings instead of lists)
        if username == 'ankita' and password == 'ankita123':
            session['admin_logged_in'] = True
            return redirect(url_for('admin_dashboard'))
        else:
            return "Invalid credentials, please try again."

    return render_template('admin_login.html')

@app.route('/admin_dashboard')
def admin_dashboard():
    if 'admin_logged_in' not in session or not session['admin_logged_in']:
        return redirect(url_for('admin_login'))
    return render_template('admin_dashboard.html')


@app.route('/view_message')
def view_message():
    data = messageData("data/faq_submissions.csv")
    return render_template("view_message.html", messages=data)


@app.route("/view_users")
def view_users():
    data = fetchUserData("data/userData.csv")
    return render_template("view_user.html", messages=data)

    


# @app.route('/faq', methods=['GET', 'POST'])
# def faq():
#     if request.method == 'POST':
#         # Get the submitted form data
#         name = request.form.get('name')
#         email = request.form.get('email')
#         question = request.form.get('question')

#         # Here, you could process the form data (e.g., save to database, send email, etc.)
#         # For now, let's just flash a success message
#         flash('Your question has been submitted successfully!', 'success')

#         # Redirect to the same FAQ page after submission
#         return redirect(url_for('faq'))

#     # Render the FAQ page on GET request
#     return render_template('faq.html')  # Assuming faq.html is in your templates folder

@app.route('/faq')
def faq():
    return render_template('faq.html')


@app.route('/prediction-history')
def prediction_history():
    return render_template('prediction_history.html')



#@app.route('/gov-schemes')

#def gov_schemes():
    # e.g. load a list of government schemes from your DB or API
   # schemes = []  # replace with real data fetch
   # return render_template('gov_schemes.html', schemes=schemes)
@app.route('/gov_schemes')
def gov_schemes():
    file_path = os.path.abspath('data/schemes.csv')
    schemes = []
    if os.path.exists(file_path):
        with open(file_path, newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            schemes = list(reader)
    return render_template('gov_schemes.html', schemes=schemes)
@app.route('/add_scheme', methods=['POST'])
def add_scheme():
    title = request.form['title']
    description = request.form['description']

    file_path = os.path.abspath('data/schemes.csv')
    file_exists = os.path.isfile(file_path)

    with open(file_path, 'a', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['Title', 'Description']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        if not file_exists:
            writer.writeheader()

        writer.writerow({'Title': title, 'Description': description})

    # Redirect to the view_schemes page after adding the new scheme
    return redirect(url_for('gov_schemes'))




@app.route('/view_schemes')
def view_schemes():
    file_path = os.path.abspath('data/schemes.csv')
    schemes = []

    if os.path.isfile(file_path):
        try:
            with open(file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                schemes = list(reader)  # All rows in the CSV
        except Exception as e:
            print(f"Error reading CSV file: {e}")
            abort(500, description="Internal Server Error while reading schemes.")
    else:
        print("CSV file not found.")

    return render_template('view_schemes.html', schemes=schemes)


#@app.route('/fertilizer-info')

#def fertilizer_info():
    # load details on recommended fertilizers
   # fert_info = []  # replace with real data fetch
    #return render_template('fertilizer_info.html', fert_info=fert_info)
@app.route('/fertilizer-info')
def fertilizer_info():
    file_path = os.path.abspath('data/fertilizers.csv')
    fert_info = []
    if os.path.exists(file_path):
        with open(file_path, newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            fert_info = list(reader)
    return render_template('fertilizer_info.html', fert_info=fert_info)


@app.route('/fertilizer-shop')

def fertilizer_shop():
    # load list of nearby or online fertilizer vendors
    shops = []  # replace with real data fetch
    return render_template('fertilizer_shop.html', shops=shops)
#@app.route('/add_fertilizer')
#def add_fertilizer():
  #  return render_template('add_fertilizer.html')  # your form template
@app.route('/add_fertilizer', methods=['GET', 'POST'])
def add_fertilizer():
    if request.method == 'POST':
        name = request.form['name']
        type_ = request.form['type']
        price = request.form['price']
        quantity = request.form['quantity']
        description = request.form['description']

        file_path = os.path.abspath('data/fertilizers.csv')
        file_exists = os.path.isfile(file_path)

        with open(file_path, 'a', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['Name', 'Type', 'Price', 'Quantity', 'Description']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

            if not file_exists:
                writer.writeheader()

            writer.writerow({
                'Name': name,
                'Type': type_,
                'Price': price,
                'Quantity': quantity,
                'Description': description
            })

        flash('Fertilizer added successfully!', 'success')  # Flash message
        return redirect(url_for('fertilizer_shop'))  # Redirect to fertilizer shop page
    return render_template('add_fertilizer.html')


@app.route('/pesticide-info')

def pesticide_info():
    # load pesticide recommendations or safety data
    pesticides = []  # replace with real data fetch
    return render_template('pesticide_info.html', pesticides=pesticides)
@app.route('/add_pesticide', methods=['POST'])
def add_pesticide():
    name = request.form['name']
    description = request.form['description']
    category = request.form['category']

    # Path to your pesticides CSV file
    file_path = os.path.abspath('data/pesticides.csv')
    file_exists = os.path.isfile(file_path)

    with open(file_path, 'a', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['name', 'description', 'category']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        if not file_exists:
            writer.writeheader()

        writer.writerow({
            'name': name,
            'description': description,
            'category': category
        })

    return redirect(url_for('pesticide_info'))  # Redirect back to the pesticide info page

@app.route('/view_pesticides')
def view_pesticides():
    pesticides = []
    file_path = os.path.join('data', 'pesticides.csv')
    if os.path.exists(file_path):
        with open(file_path, newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            pesticides = list(reader)
    return render_template('view_pesticides.html', pesticides=pesticides)







@app.route('/fertilizer_recom', methods=['GET', 'POST'])
def fertilizer_recom():
    recommendation = ''
    if request.method == 'POST':
        nitrogen = int(request.form['nitrogen'])
        phosphorus = int(request.form['phosphorus'])
        potassium = int(request.form['potassium'])

        messages = []
        if nitrogen < 80:
            messages.append("🔹 Use Urea or Ammonium Nitrate to increase Nitrogen.")
        if phosphorus < 40:
            messages.append("🔹 Apply Single/Triple Super Phosphate to boost Phosphorus.")
        if potassium < 35:
            messages.append("🔹 Use Muriate of Potash (MOP) or Sulfate of Potash (SOP) for Potassium.")

        if not messages:
            recommendation = "✅ Your soil NPK values are sufficient. No additional fertilizers needed."
        else:
            recommendation = "<br>".join(messages)

    return render_template('fertilizer_recom.html', recommendation=recommendation)

if __name__ == '__main__':
    app.run(debug=True)

