# Defense Questions and Answers Deep

## Why did you use SUMO?

SUMO allows microscopic traffic simulation on a road network. It gives variables
per road segment such as speed, density, waiting time and time loss. These are
exactly the variables needed to define and predict congestion.

## Why simulated data and not real sensors?

Real sensor data was not available for the Rabat-Agdal perimeter. SUMO gives a
controlled environment where scenarios and hours can be generated. The limitation
is that results are a proof of concept, not a calibrated real-time deployment.

## Why Rabat-Agdal?

It is a realistic urban perimeter with important mobility points such as Gare
Rabat-Agdal, Avenue de France and Arribat Center. It is small enough for a PFA
and rich enough to show congestion, routes and intersections.

## What is `edge_id`?

It is the SUMO identifier of a road segment. It is the key used to connect raw
traffic data, predictions, segment metrics and route geometry.

## What is `waitingTime`?

It is the time vehicles spend waiting on a segment. High waiting time suggests
queues or blocked movement.

## What is `timeLoss`?

It is the time lost compared with ideal/free-flow travel. High `timeLoss`
indicates traffic delay.

## How is the congestion target built?

The project normalizes speed, density, waiting time, occupancy and time loss,
then computes:

```text
0.35*(1-speed_norm) + 0.25*density_norm + 0.20*waitingTime_norm
+ 0.10*occupancy_norm + 0.10*timeLoss_norm
```

The score is split into three classes: fluid, moderate and strong congestion.

## How is data leakage avoided?

Columns used to build the target, such as `congestion_score` and `*_norm`, are
not used as prediction features in the final app model. The app uses the exact
feature list from `best_model_metadata.json`.

## Why lag features?

Tabular models see one row at a time. Lag features add recent memory from the
same `scenario_type + edge_id`, for example previous speed and previous density.

## Why did LSTM underperform or remain exploratory?

The sequence models learn temporal transitions, but with the current simulated
dataset and settings, tabular models performed better. LSTM remains useful to
show exploration of temporal Deep Learning.

## Why did Random Forest / Gradient Boosting perform better?

The target is constructed from tabular traffic indicators, so tree-based models
are naturally well suited. They handle nonlinear thresholds in density, time
loss and speed effectively.

## Why is the score very high for the Colab model?

The target is engineered from SUMO variables, not manually observed labels.
Because the model receives related traffic variables, the classification problem
can become easy. This is acceptable for proof of concept but must be presented
honestly.

## Why use Colab?

Colab provides a clean training environment and easier compute. The final model
is exported as `best_model.joblib`, then integrated locally in VS Code/Streamlit.

## What are checkpoints?

Checkpoints are saved model states or artifacts that preserve training results.
For the final app, the checkpoint-like artifacts are the model file and metadata.

## Why does `best_model_metadata.json` exist?

It stores the model name, metrics, target and exact feature order. This prevents
feature-order mistakes during inference.

## Why does the app use `best_model.joblib`?

It is the active model exported from Colab. The app loads it through
`app/config/model_paths.py` and aligns inputs with metadata.

## How does route recommendation work?

Each route is split into segments. For each segment, the app predicts congestion
and loads metrics such as density, time loss, reliability and ISI. A weighted
score is calculated; the route with the lowest score is recommended.

## How does the dashboard help a supervisor?

It shows network-level stress indicators: segments near traffic lights, maximum
ISI, median ISI, average reliability, critical segments and stressed
intersections.

## What does Plan A / Plan B mean?

Plan A is the current traffic-light plan. Plan B is an exploratory modification
where green phases are increased by 10%. The comparison shows whether average
time loss improved.

## Limitations

- simulated data, not real sensors;
- limited perimeter;
- not a full GPS;
- Plan B is not full traffic-light optimization;
- high model scores should be interpreted carefully.

## Future Improvements

- add real traffic sensors or IoT data;
- calibrate SUMO with observed travel times;
- expand the network;
- optimize traffic-light programs dynamically;
- deploy the model with consistent package versions.
