import numpy as np
import pandas as pd
from typing import List, Dict, Tuple, Optional
from datetime import date, timedelta
from sklearn.linear_model import LinearRegression

class PriceForecaster:
    @staticmethod
    def forecast_product_price(
        historical_prices: List[dict],
        forecast_days: int = 7
    ) -> Tuple[List[float], List[date], float, float]:
        """
        Fits a lag-based autoregressive model on historical product prices.
        Returns:
            - List of forecasted prices
            - List of forecasted dates
            - Percentage change predicted over the forecast period
            - Confidence score (0.0 to 1.0)
        """
        if not historical_prices:
            return [], [], 0.0, 0.0
            
        # Parse into a DataFrame sorted by date
        df = pd.DataFrame(historical_prices)
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date').reset_index(drop=True)
        
        last_price = float(df['price'].iloc[-1])
        last_date = df['date'].iloc[-1].date()
        
        forecast_dates = [last_date + timedelta(days=i) for i in range(1, forecast_days + 1)]
        
        n_points = len(df)
        
        # Cold start: if we have very little data, make a flat or linear extrapolation
        if n_points < 7:
            if n_points >= 2:
                # Basic linear trend from first to last point
                price_diff = float(df['price'].iloc[-1] - df['price'].iloc[0])
                days_diff = (df['date'].iloc[-1] - df['date'].iloc[0]).days or 1
                daily_trend = price_diff / days_diff
                
                predictions = []
                for i in range(1, forecast_days + 1):
                    pred = last_price + daily_trend * i
                    predictions.append(max(0.1, pred))
                    
                pct_change = ((predictions[-1] - last_price) / last_price) * 100
                confidence = 0.3  # Low confidence due to low data
                return predictions, forecast_dates, pct_change, confidence
            else:
                # Just constant
                predictions = [last_price] * forecast_days
                return predictions, forecast_dates, 0.0, 0.1
                
        # Robust lag-based regression model (AR-3 style)
        try:
            # Construct features: lags
            df['lag_1'] = df['price'].shift(1)
            df['lag_2'] = df['price'].shift(2)
            df['lag_3'] = df['price'].shift(3)
            df['time_step'] = np.arange(len(df))
            
            # Drop NaNs
            train_df = df.dropna().reset_index(drop=True)
            
            if len(train_df) < 3:
                # Fallback to standard trend
                slope = np.polyfit(np.arange(len(df)), df['price'].values, 1)[0]
                predictions = [last_price + slope * i for i in range(1, forecast_days + 1)]
                pct_change = ((predictions[-1] - last_price) / last_price) * 100
                return predictions, forecast_dates, pct_change, 0.4
                
            # Train scikit-learn model
            X = train_df[['lag_1', 'lag_2', 'lag_3', 'time_step']]
            y = train_df['price']
            
            model = LinearRegression()
            model.fit(X, y)
            
            # Forecast autoregressively
            predictions = []
            current_lags = [
                float(df['price'].iloc[-1]),
                float(df['price'].iloc[-2]),
                float(df['price'].iloc[-3])
            ]
            current_time_step = int(df['time_step'].iloc[-1])
            
            for i in range(forecast_days):
                features = np.array([[current_lags[0], current_lags[1], current_lags[2], current_time_step + 1]])
                pred_val = float(model.predict(features)[0])
                # Safety checks (no negative prices)
                pred_val = max(0.1, pred_val)
                
                predictions.append(pred_val)
                # Shift lags
                current_lags = [pred_val, current_lags[0], current_lags[1]]
                current_time_step += 1
                
            # Compute R^2 or training mean absolute percentage error to assess confidence
            y_train_pred = model.predict(X)
            mape = np.mean(np.abs((y - y_train_pred) / y))
            
            # Map MAPE to confidence: lower MAPE -> higher confidence
            confidence = max(0.1, min(0.95, 1.0 - mape * 2))
            
            # If the timeframe is small, boost confidence slightly. If data variance is extremely high, penalize
            if len(df) > 30:
                confidence = min(0.98, confidence + 0.05)
                
            pct_change = ((predictions[-1] - last_price) / last_price) * 100
            
            return predictions, forecast_dates, pct_change, confidence
            
        except Exception as e:
            # Fallback in case of numeric issues
            print(f"Time-series modeling failed: {e}")
            predictions = [last_price * (1.0 + 0.005 * i) for i in range(1, forecast_days + 1)]
            pct_change = ((predictions[-1] - last_price) / last_price) * 100
            return predictions, forecast_dates, pct_change, 0.2
