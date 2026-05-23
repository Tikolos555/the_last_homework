import json
from flask import Flask, request, render_template_string
from openpyxl import load_workbook

app = Flask(__name__)

WB_PATH = 'python-2025.xlsx' 

def load_students_and_scores():
    wb = load_workbook(WB_PATH, data_only=True)

    ws_итоги = wb['Итоги']
    students = []         
    name_to_group = {}
    name_to_grade = {}

    for row in ws_итоги.iter_rows(min_row=3, values_only=True):
        name = row[0]            
        group = row[1]           
        grade = row[7]         
        if name is None:
            continue
        students.append({'name': name, 'group': str(int(group)), 'grade': grade})
        name_to_group[name] = str(int(group))
        name_to_grade[name] = grade


    ws_hw1 = wb['hw-01-git']
    hw1_scores = {}
    for row in ws_hw1.iter_rows(min_row=2, values_only=True):
        name = row[0]
        score = row[3]   
        if name and score is not None:
            hw1_scores[name] = float(score)

    ws_hw2 = wb['hw-02-data-types']
    hw2_scores = {}
    for row in ws_hw2.iter_rows(min_row=2, values_only=True):
        name = row[0]
        score = row[3]
        if name and score is not None:
            hw2_scores[name] = float(score)

    return students, name_to_group, name_to_grade, hw1_scores, hw2_scores

students_data, group_map, grade_map, hw1, hw2 = load_students_and_scores()
all_names = [s['name'] for s in students_data]

def mean_score(scores_dict, student_list):
    vals = [scores_dict[n] for n in student_list if n in scores_dict]
    if not vals:
        return 0.0
    return sum(vals) / len(vals)

@app.route('/names')
def get_names():
    return {'names': all_names}

@app.route('/<hw_name>/mean_score')
def mean_all(hw_name):
    if hw_name not in ('hw-01', 'hw-02'):
        return {'error': 'ну нет такого дз'}, 404
    scores = hw1 if hw_name == 'hw-01' else hw2
    return {'mean_score': mean_score(scores, all_names)}

@app.route('/<hw_name>/<group_id>/mean_score')
def mean_group_path(hw_name, group_id):
    if hw_name not in ('hw-01', 'hw-02'):
        return {'error': 'ну вот нет такого дз'}, 404
    group_students = [s['name'] for s in students_data if s['group'] == group_id]
    scores = hw1 if hw_name == 'hw-01' else hw2
    return {'mean_score': mean_score(scores, group_students)}

@app.route('/mean_score')
def mean_query():
    hw_name = request.args.get('hw_name')
    group_id = request.args.get('group_id')
    if not hw_name or not group_id:
        return {'error': 'ммммммммм'}, 400
    if hw_name not in ('hw-01', 'hw-02'):
        return {'error': 'нет блин такого дз'}, 404
    group_students = [s['name'] for s in students_data if s['group'] == group_id]
    scores = hw1 if hw_name == 'hw-01' else hw2
    return {'mean_score': mean_score(scores, group_students)}

@app.route('/mark')
def mark():
    student_id = request.args.get('student_id')
    group_id = request.args.get('group_id')
    if student_id is not None:
        name = all_names[idx]
        grade = grade_map.get(name)
        if grade is None or grade == '':
            return {'mark': None}
        return {'mark': float(grade)}
    elif group_id is not None:
        group_students = [s for s in students_data if s['group'] == group_id]
        grades = [s['grade'] for s in group_students if isinstance(s['grade'], (int, float))]
        if not grades:
            return {'average_mark': 0.0}
        return {'average_mark': sum(grades) / len(grades)}

@app.route('/course_table')
def course_table():
    hw_name = request.args.get('hw_name')
    if not hw_name:
        return {'error': 'нет, пон?'}, 400

    group_id = request.args.get('group_id')
    scores = hw1 if hw_name == 'hw-01' else hw2

    if group_id:
        student_list = [s['name'] for s in students_data if s['group'] == group_id]
    else:
        student_list = all_names

    rows = []
    for name in student_list:
        group = group_map.get(name, '')
        score = scores.get(name, '-')
        rows.append((name, group, score))

    html = '''
    <html><body>
    <h2>Домашнее задание: {{ hw_name }}</h2>
    <table border="1">
        <tr><th>Студент</th><th>Группа</th><th>Балл</th></tr>
        {% for row in rows %}
        <tr><td>{{ row[0] }}</td><td>{{ row[1] }}</td><td>{{ row[2] }}</td></tr>
        {% endfor %}
    </table>
    </body></html>
    '''
    return render_template_string(html, hw_name=hw_name, rows=rows)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=1337, debug=False)