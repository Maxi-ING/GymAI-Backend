import math
from abc import ABC, abstractmethod

import numpy as np
from sklearn.linear_model import LinearRegression

from app.modules.predictions.schemas import Prediction

MODEL_VERSION = "lineal_semanal_v3"
MAX_LOAD = 600


class PredictorCarga(ABC):
    @abstractmethod
    def predecir(self, historial: list[dict]) -> Prediction:
        """Contrato independiente de SQLAlchemy, HTTP y scikit-learn."""


class PredictorLineal(PredictorCarga):
    def predecir(self, historial):
        base = {
            "semanas_observadas": len(historial),
            "historial": historial,
            "modelo_version": MODEL_VERSION,
        }

        def result(state, message, **values):
            return Prediction(estado=state, mensaje=message, **base, **values)

        if len(historial) < 4:
            return result(
                "historial_insuficiente",
                "Se necesitan cuatro semanas distintas del mismo ejercicio y con las mismas repeticiones.",
            )
        x = np.array([p["semana"] for p in historial], dtype=float).reshape(-1, 1)
        y = np.array([p["carga_kg"] for p in historial], dtype=float)
        if not np.isfinite(x).all() or not np.isfinite(y).all() or np.any(np.diff(x[:, 0]) <= 0):
            return result(
                "no_estimable",
                "No estimable con suficiente fiabilidad: revisa las fechas y los valores del historial.",
            )
        if np.max(np.diff(x[:, 0])) > 4:
            return result(
                "no_estimable",
                "No estimable con suficiente fiabilidad: hay intervalos de más de cuatro semanas sin registros comparables.",
            )

        # Cada punto se valida usando solo puntos anteriores, nunca datos futuros.
        errors, baseline_errors = [], []
        for end in range(2, len(historial)):
            trial = LinearRegression().fit(x[:end], y[:end])
            errors.append(abs(float(trial.predict(x[end : end + 1])[0]) - y[end]))
            baseline_errors.append(abs(float(y[end - 1] - y[end])))
        mae, baseline = float(np.mean(errors)), float(np.mean(baseline_errors))
        metrics = {
            "error_mae_kg": round(mae, 3),
            "error_referencia_kg": round(baseline, 3),
            "validaciones_temporales": len(errors),
        }
        model = LinearRegression().fit(x, y)
        slope = float(model.coef_[0])
        if slope <= 0:
            return result(
                "sin_tendencia_positiva",
                "El historial no muestra una tendencia de carga ascendente.",
                pendiente_kg_semana=round(slope, 4),
                **metrics,
            )
        # Umbrales operativos del curso: no son umbrales médicos ni confianza estadística.
        if slope < 0.05:
            return result(
                "no_estimable",
                "No estimable con suficiente fiabilidad: la variación semanal es demasiado pequeña.",
                **metrics,
            )
        if mae > max(2.0, float(np.median(y)) * 0.10):
            return result(
                "no_estimable",
                "No estimable con suficiente fiabilidad: el error observado en semanas posteriores es demasiado alto.",
                **metrics,
            )
        if mae > baseline * 1.1 + 0.1:
            return result(
                "no_estimable",
                "No estimable con suficiente fiabilidad: la regresión no mejora suficientemente la referencia de repetir la última carga.",
                **metrics,
            )
        next_week = int(x[-1, 0]) + 1
        next_load = float(model.predict([[next_week]])[0])
        if not math.isfinite(next_load) or not 0 <= next_load <= MAX_LOAD:
            return result(
                "no_estimable",
                "La estimación de la próxima semana queda fuera del rango de cargas del sistema.",
                **metrics,
            )
        next_load = round(next_load, 2)
        return result(
            "estimado",
            "Estimación para la semana siguiente al último registro comparable.",
            pendiente_kg_semana=round(slope, 4),
            siguiente_carga_kg=next_load,
            proyeccion=[{"semana": next_week, "carga_kg": next_load}],
            **metrics,
        )
