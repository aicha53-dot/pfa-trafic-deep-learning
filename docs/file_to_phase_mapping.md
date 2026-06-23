# File to Phase Mapping

| File | Phase | Role | Input/Output | Active/Archived | Used by app | Used by training | Used by docs |
|---|---|---|---|---|---|---|---|
| `data/raw/sumo_runs/2026-04-25-09-15-50/osm.net.xml.gz` | 1/5 | SUMO network for route geometry | input | active | yes | no | yes |
| `archive/old_data/raw_sumo_runs/` | 1 | raw SUMO traces | input/archive | archived | no | no | yes |
| `archive/old_data/dataset_traffic_phase2.csv` | 2 | fused raw dataset | output | archived | no | reproducibility | yes |
| `archive/old_data/dataset_traffic_phase2_enriched.csv` | 2 | enriched context dataset | output | archived | no | reproducibility | yes |
| `data/processed/dataset_traffic_phase2_v2.csv` | 2 | target-building dataset | output | active but archival candidate | no | no | yes |
| `data/processed/dataset_traffic_phase2_v3_lag_clean.csv` | 2/5 | edge-level active dataset | output/input | active | yes | sequence source | yes |
| `data/final/traffic_congestion_model_dataset_v2.csv` | 3/6 | final tabular training dataset | input | active | test script | yes | yes |
| `archive/old_data/lstm_sequences_v1.npz` | 3 | LSTM sequence dataset | output | archived | no | historical DL | yes |
| `models/best_model.joblib` | 6 | active Colab model | output | active | yes | no | yes |
| `models/best_model_metadata.json` | 6 | metadata and feature order | output | active | yes | yes | yes |
| `archive/old_models/best_random_forest_v2.pkl` | 3 | old RF model | output | archived | no | historical | yes |
| `archive/old_models/random_forest_v2_phase3.pkl` | 3 | Phase 3 RF benchmark | output | archived | no | historical | yes |
| `archive/old_models/gradient_boosting_v2_phase3.pkl` | 3 | Phase 3 GB benchmark | output | archived | no | historical | yes |
| `archive/old_models/lstm_v1.pt` | 3 | old LSTM | output | archived | no | historical | yes |
| `archive/old_models/lstm_v1_phase3.pt` | 3 | Phase 3 LSTM | output | archived | no | historical | yes |
| `archive/old_models/bilstm_attention_phase3.pt` | 3 | Phase 3 BiLSTM attention | output | archived | no | historical | yes |
| `data/processed/edge_traffic_management_metrics.csv` | 4/5 | edge metrics for dashboard/routes | output/input | active | yes | no | yes |
| `data/processed/intersection_stress_index.csv` | 4/5 | intersection stress table | output/input | active | yes | no | yes |
| `data/processed/top_critical_traffic_segments.csv` | 4/5 | critical segment table | output/input | active | yes | no | yes |
| `data/processed/traffic_light_plan_ab_comparison.csv` | 4/5 | traffic light plan comparison | output/input | active | yes | no | yes |
| `archive/old_data/edge_traffic_light_features.csv` | 4 | intermediate TLS edge flags | output | archived | no | no | yes |
| `app/streamlit_app.py` | 5 | app entry point | code | active | yes | no | yes |
| `app/data_access/edge_predictor.py` | 5/6 | model loading and edge prediction | code | active | yes | no | yes |
| `app/domain/route_recommender.py` | 5 | route scoring | code | active | yes | no | yes |
| `app/routing/sumo_routes.py` | 5 | SUMO graph routing | code | active | yes | no | yes |
| `app/ui/supervisor_dashboard.py` | 5 | dashboard UI | code | active | yes | no | yes |
| `scripts/test_best_model.py` | 6 | model smoke test | code | active | no | yes | yes |
| `scripts/test_edge_predictor_integration.py` | 6 | app-model integration test | code | active | no | yes | yes |
| `docs/metrics/` | 3/4 | historical metrics | documentation | active | no | no | yes |
| `README.md` | all | project overview | documentation | active | no | no | yes |
