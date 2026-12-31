# Getting started

## Local Jupyter
```sh
git clone https://github.com/chosarlol/TSA301-M2-G07-US-Vehicle-Miles-Traveled-Forecasting.git
cd TSA301-M2-G07-US-Vehicle-Miles-Traveled-Forecasting
python -m pip install -r requirements.txt
jupyter notebook
```
Open `notebooks/` and run the notebooks in number order. The setup cell finds the repository root, and the data is already in `data/raw/`.

Tested with Python 3.14.0, pandas 2.3.3, numpy 2.3.5, matplotlib 3.10.8 and statsmodels 0.14.6.

## Streamlit app
From the repository root, after installing the requirements:
```sh
python -m streamlit run app/streamlit_app.py
```
Press Ctrl+C in the terminal to stop it.

## Google Colab
Run this in the first cell of the notebook:
```python
!git clone https://github.com/chosarlol/TSA301-M2-G07-US-Vehicle-Miles-Traveled-Forecasting.git
%cd TSA301-M2-G07-US-Vehicle-Miles-Traveled-Forecasting
%pip install -r requirements.txt
```
If the repository is private, upload its ZIP and extract it instead. Colab storage is temporary, so download anything you want to keep.

## Which notebook needs which
| Notebook | Needs |
|---|---|
| 01, 02, 03, 05 | Only the raw CSV |
| 04 | `results/validation_predictions.csv`, written by 03 |
| 06 | `results/validation_errors_selected.csv`, written by 05 |

## Common problems
- **"Open the extracted repository..."**: Jupyter was started outside the repository. Start it from the repository root.
- **"Run notebook 03 first" or "Run notebook 05 first"**: a file from an earlier notebook is missing. Run the notebooks in number order.
- **"No module named ..."**: the notebook kernel uses a different Python from the one where you installed the packages.
