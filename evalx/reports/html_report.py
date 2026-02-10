from typing import Dict, Any
import os
from jinja2 import Template

TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>EvalX Report</title>
    <style>
        body { font-family: sans-serif; margin: 2rem; }
        h1 { color: #333; }
        .summary { background: #f4f4f4; padding: 1rem; border-radius: 5px; margin-bottom: 2rem; }
        .metric { font-size: 1.2rem; font-weight: bold; }
        table { width: 100%; border-collapse: collapse; margin-top: 1rem; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
        th { background-color: #f2f2f2; }
        tr:nth-child(even) { background-color: #f9f9f9; }
    </style>
</head>
<body>
    <h1>EvalX Evaluation Report</h1>
    
    {% for task_name, task_results in results.items() %}
    <div class="summary">
        <h2>Task: {{ task_name }}</h2>
        <h3>Metrics</h3>
        <ul>
        {% for evaluator, metrics in task_results.metrics.items() %}
            <li><strong>{{ evaluator }}:</strong> {{ metrics }}</li>
        {% endfor %}
        </ul>
    </div>
    
    <h3>Detailed Results (First 50)</h3>
    <table>
        <thead>
            <tr>
                <th>Input</th>
                <th>Prediction</th>
                <th>Reference</th>
            </tr>
        </thead>
        <tbody>
            {% for row in task_results.details[:50] %}
            <tr>
                <td>{{ row.input }}</td>
                <td>{{ row.prediction }}</td>
                <td>{{ row.reference }}</td>
            </tr>
            {% endfor %}
        </tbody>
    </table>
    <hr>
    {% endfor %}
</body>
</html>
"""

class HTMLReportGenerator:
    """
    Generates an HTML report from evaluation results.
    """
    
    def __init__(self, output_dir: str):
        self.output_dir = output_dir
        
    def generate(self, results: Dict[str, Any], filename: str):
        """
        Render HTML report.
        """
        os.makedirs(self.output_dir, exist_ok=True)
        path = os.path.join(self.output_dir, filename)
        
        template = Template(TEMPLATE)
        html_content = template.render(results=results)
        
        with open(path, 'w') as f:
            f.write(html_content)
            
        return path
