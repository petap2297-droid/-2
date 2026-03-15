import plotly.graph_objects as go
import numpy as np
import json
import os


def load_json_data(filename):
    path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'model_training', 'plots', filename)
    if os.path.exists(path):
        with open(path, 'r') as f:
            return json.load(f)
    return None


def get_accuracy_plot():
    data = load_json_data('training_history.json')
    if not data:
        return "<p>Данные не найдены</p>"

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        y=data['accuracy'], mode='lines+markers', name='Train'
    ))
    fig.add_trace(go.Scatter(
        y=data['val_accuracy'], mode='lines+markers', name='Validation'
    ))
    fig.update_layout(title='Точность по эпохам', xaxis_title='Эпоха', yaxis_title='Точность')
    return fig.to_html()


def get_distribution_plot():
    data = load_json_data('class_distribution.json')
    if not data:
        return "<p>Данные не найдены</p>"

    fig = go.Figure(data=[
        go.Bar(name='Train', x=list(range(len(data['train']))), y=data['train']),
        go.Bar(name='Validation', x=list(range(len(data['valid']))), y=data['valid'])
    ])
    fig.update_layout(title='Распределение по классам', barmode='group')
    return fig.to_html()


def get_accuracy_scatter(y_true, y_pred):
    correct = (y_true == y_pred).astype(int)
    fig = go.Figure(data=[
        go.Scatter(
            x=list(range(len(y_true))),
            y=correct,
            mode='markers',
            marker=dict(color=['green' if c else 'red' for c in correct])
        )
    ])
    fig.update_layout(title='Точность по записям', xaxis_title='Запись', yaxis_title='Верно/Неверно')
    return fig.to_html()


def get_top5_plot(y_true):
    unique, counts = np.unique(y_true, return_counts=True)
    top5 = np.argsort(counts)[-5:][::-1]
    fig = go.Figure(data=[
        go.Bar(
            x=[f'Класс {unique[i]}' for i in top5],
            y=[counts[i] for i in top5]
        )
    ])
    fig.update_layout(title='Топ-5 классов')
    return fig.to_html()