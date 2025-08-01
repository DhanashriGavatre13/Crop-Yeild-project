import csv

def messageData(csv_file_path):
    data = []
    with open(csv_file_path, mode='r', newline='', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        for row in reader:
            processed_row = {
                'name': row['Name'].strip(),
                'email': row['Email'].strip(),
                'question': row['Question'].strip()
            }
            data.append(processed_row)
    return data


def  fetchUserData(csv_file_path):
    data = []
    with open(csv_file_path, mode='r', newline='', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        for row in reader:
            processed_row = {
                'username': row['username'].strip(),
                'email': row['email'].strip(),
            }
            data.append(processed_row)
    return data
    