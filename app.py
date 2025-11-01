from flask import Flask, render_template, request
import requests

app = Flask(__name__)

API_KEY = "2b10dfVxL4LoT2j5hawhD0MuDO"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/identify', methods=['POST'])
def identify_plant():
    if 'file' not in request.files:
        return "No file uploaded!"
    file = request.files['file']
    if file.filename == '':
        return "No selected file!"
    
    organ = request.form.get('organ', 'leaf')

    files = {'images': (file.filename, file.stream, file.content_type)}
    data = {'organs': organ}

    response = requests.post(
        'https://my-api.plantnet.org/v2/identify/all',
        params={'api-key': API_KEY},
        files=files,
        data=data
    )
 
    result = response.json()
    if 'results' not in result or not result['results']:
        return "No plant identified. Try another image."

    best_match = result['results'][0]
    plant_name = best_match['species'].get('scientificNameWithoutAuthor', 'Unknown')
    common_name = best_match['species'].get('commonNames', ['N/A'])[0]
    score = round(best_match.get('score', 0) * 100, 2)

    image_url = None
    if 'images' in best_match and best_match['images']:
        img_data = best_match['images'][0]
        if 'url' in img_data and 'm' in img_data['url']:
            image_url = img_data['url']['m']

    # Get description from Wikipedia
    wiki_summary = "No description available."
    try:
        wiki_res = requests.get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{plant_name}")
        if wiki_res.status_code == 200:
            wiki_data = wiki_res.json()
            wiki_summary = wiki_data.get('extract', "No description found.")
    except:
        pass

    care_tips = [
        f"Ensure {common_name} gets enough sunlight.",
        "Water moderately — avoid overwatering.",
        "Use well-drained soil for best growth.",
        "Keep away from pests and extreme temperatures."
    ]

    return render_template(
        'result.html',
        plant_name=plant_name,
        common_name=common_name,
        score=score,
        image_url=image_url,
        wiki_summary=wiki_summary,
        care_tips=care_tips
    )

if __name__ == '__main__':
    app.run(debug=True)
