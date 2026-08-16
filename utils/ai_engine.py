from sklearn.linear_model import LinearRegression
import numpy as np


def predict_price(prices):
    if len(prices) < 3:
        return None

    X = np.arange(len(prices)).reshape(-1, 1)
    y = np.array(prices)

    model = LinearRegression()
    model.fit(X, y)

    next_day = np.array([[len(prices)]])
    prediction = model.predict(next_day)[0]

    return round(prediction, 2)


def get_recommendation(prices, prediction):

    if not prediction:
        return "Not enough data"

    current = prices[-1]

    if prediction < current:
        return "WAIT (price may drop)"

    elif prediction > current:
        return "BUY NOW (price may rise)"

    return "STABLE"


def get_trend(prices):

    if len(prices) < 2:
        return "No trend"

    if prices[-1] > prices[0]:
        return "📈 Increasing"

    elif prices[-1] < prices[0]:
        return "📉 Decreasing"

    return "➡ Stable"
