PYTHON = python

.PHONY: setup pipeline dashboard

setup:
	$(PYTHON) -m pip install -r requirements.txt

pipeline:
	$(PYTHON) load_data.py
	$(PYTHON) part2_summary.py
	$(PYTHON) part3_analysis.py
	$(PYTHON) part4_subset_analysis.py

dashboard:
	streamlit run dashboard_app.py --server.headless true --server.port 8501
