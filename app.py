from flask import Flask, request, render_template, jsonify
from math import sqrt
from datetime import datetime

app = Flask('my_distance')

distances = []


def calculate_distance(x1, y1, x2, y2):
    return sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)


def parse_point(point_str):
    parts = point_str.split(',')
    return int(parts[0].strip()), int(parts[1].strip())


@app.route('/', methods=['GET', 'POST'])
def html_calculate():
    if request.method == 'GET':
        return render_template('index.html', result=None)

    start_x, start_y = parse_point(request.form['apoint'])
    end_x, end_y = parse_point(request.form['bpoint'])
    distance = calculate_distance(start_x, start_y, end_x, end_y)

    result = {
        'requested_at': datetime.now(),
        'result_distance': distance,
        'start_point': [start_x, start_y],
        'end_point': [end_x, end_y]
    }
    distances.append(result)
    return render_template('index.html', result=result)


@app.route('/api', methods=['GET'])
def api_index():
    return jsonify({'message': 'Distance API', 'version': '1.0'})


@app.route('/api/distances', methods=['GET'])
def get_distances():
    result = [
        {
            'requested_at': str(d['requested_at']),
            'result_distance': d['result_distance'],
            'start_point': d['start_point'],
            'end_point': d['end_point']
        }
        for d in distances
    ]
    return jsonify(result)


@app.route('/api/distances', methods=['POST'])
def create_distance():
    data = request.get_json()
    if not data or 'start_point' not in data or 'end_point' not in data:
        return jsonify({'error': 'start_point and end_point are required'}), 400

    start_x, start_y = parse_point(data['start_point'])
    end_x, end_y = parse_point(data['end_point'])
    distance = calculate_distance(start_x, start_y, end_x, end_y)

    result = {
        'requested_at': str(datetime.now()),
        'result_distance': distance,
        'start_point': [start_x, start_y],
        'end_point': [end_x, end_y]
    }
    distances.append({
        'requested_at': datetime.now(),
        'result_distance': distance,
        'start_point': [start_x, start_y],
        'end_point': [end_x, end_y]
    })
    return jsonify(result), 201