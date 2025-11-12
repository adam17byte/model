from flask import Flask, request, render_template_string
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
import numpy as np
import os

app = Flask(__name__)

# ====== 1️⃣ LOAD MODEL ======
MODEL_PATH = 'model_temantukang.keras'
model = load_model(MODEL_PATH)

# ====== 2️⃣ LABEL DAN PENYEBAB ======
LABELS = {
    'atap bocor': 'Kemungkinan terjadi kebocoran atau genteng retak karena cuaca ekstrem atau usia bahan.',
    'dinding retak': 'Kemungkinan ada retakan akibat pergerakan struktur bangunan atau kelembapan tinggi.',
    'cat mengelupas': 'Kemungkinan cat mengelupas karena lembap, permukaan kotor, atau kualitas cat rendah.',
    'korosi ': 'Kemungkinan engsel karatan atau kayu memuai akibat perubahan suhu dan kelembapan.',
    'lantai retak': 'Kemungkinan keretakan atau terangkat karena tekanan pondasi atau pemasangan kurang rapi.'
}

# ====== 3️⃣ FUNGSI PREDIKSI ======
def predict_image(img_path):
    img = image.load_img(img_path, target_size=(224, 224))
    img_array = image.img_to_array(img) / 255.0
    img_array = np.expand_dims(img_array, axis=0)

    pred = model.predict(img_array)
    class_idx = np.argmax(pred, axis=1)[0]
    label_name = list(LABELS.keys())[class_idx]
    cause = LABELS[label_name]
    return label_name, cause

# ====== 4️⃣ HALAMAN HTML ======
HTML_PAGE = '''
<!doctype html>
<html lang="id">
<head>
  <meta charset="utf-8">
  <title>Deteksi Kerusakan Rumah</title>
  <style>
    body { font-family: Arial; background: #f4f4f4; padding: 30px; text-align: center; }
    .container { background: white; padding: 25px; border-radius: 12px; box-shadow: 0 0 12px #ccc; display: inline-block; }
    h1 { color: #333; margin-bottom: 20px; }
    img { max-width: 300px; margin-top: 20px; border-radius: 10px; }
    .result { margin-top: 20px; font-size: 18px; color: #333; }
    .label { font-weight: bold; font-size: 22px; color: #007bff; }
  </style>
</head>
<body>
  <div class="container">
    <h1>🛠️ Deteksi Kerusakan Rumah</h1>
    <form method="POST" action="/" enctype="multipart/form-data">
      <input type="file" name="file" accept="image/*" required>
      <br><br>
      <button type="submit">Upload & Deteksi</button>
    </form>

    {% if filename %}
      <h2>Hasil Deteksi:</h2>
      <img src="{{ url_for('static', filename='uploads/' + filename) }}">
      <div class="result">
        <p class="label">{{ label_text }}</p>
        <p>{{ cause }}</p>
      </div>
    {% endif %}
  </div>
</body>
</html>
'''

# ====== 5️⃣ ROUTE UNTUK UPLOAD ======
@app.route('/', methods=['GET', 'POST'])
def upload_predict():
    if request.method == 'POST':
        file = request.files['file']
        if not file:
            return render_template_string(HTML_PAGE, filename=None)

        upload_folder = os.path.join('static', 'uploads')
        os.makedirs(upload_folder, exist_ok=True)
        filepath = os.path.join(upload_folder, file.filename)
        file.save(filepath)

        label_name, cause = predict_image(filepath)
        label_text = label_name.capitalize()

        return render_template_string(
            HTML_PAGE,
            filename=file.filename,
            label_text=label_text,
            cause=cause
        )

    return render_template_string(HTML_PAGE, filename=None)

# ====== 6️⃣ JALANKAN SERVER ======
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
