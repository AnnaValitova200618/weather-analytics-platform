"""Execute notebook and save outputs separately from its source."""
from pathlib import Path
import nbformat
from nbclient import NotebookClient
ROOT = Path(__file__).resolve().parents[1]
def main():
    notebook = nbformat.read(ROOT / 'analytics/notebooks/weather_analysis.ipynb', as_version=4)
    NotebookClient(notebook, timeout=180, kernel_name='python3',
        resources={'metadata': {'path': str(ROOT)}}).execute()
    target = ROOT / 'analytics/results/weather_analysis.executed.ipynb'
    target.parent.mkdir(exist_ok=True)
    nbformat.write(notebook, target)
    print('Executed notebook saved:', target)
if __name__ == '__main__': main()
