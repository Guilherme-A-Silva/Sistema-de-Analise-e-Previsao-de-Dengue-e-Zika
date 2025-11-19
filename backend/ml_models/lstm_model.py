"""
Módulo para treinamento e predição usando LSTM
"""
import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint
import os
from django.conf import settings


class LSTMPredictor:
    def __init__(self, sequence_length=30, features=1):
        self.sequence_length = sequence_length
        self.features = features
        self.scaler = MinMaxScaler()
        self.model = None
        
    def prepare_data(self, data, sequence_length=None):
        """Prepara dados para treinamento LSTM"""
        if sequence_length is None:
            sequence_length = self.sequence_length
            
        # Normalizar dados
        scaled_data = self.scaler.fit_transform(data.values.reshape(-1, 1))
        
        X, y = [], []
        for i in range(sequence_length, len(scaled_data)):
            X.append(scaled_data[i-sequence_length:i, 0])
            y.append(scaled_data[i, 0])
        
        X, y = np.array(X), np.array(y)
        X = X.reshape((X.shape[0], X.shape[1], 1))
        
        return X, y
    
    def build_model(self, input_shape):
        """Constrói modelo LSTM"""
        model = Sequential([
            LSTM(50, return_sequences=True, input_shape=input_shape),
            Dropout(0.2),
            LSTM(50, return_sequences=True),
            Dropout(0.2),
            LSTM(50),
            Dropout(0.2),
            Dense(1)
        ])
        
        model.compile(optimizer='adam', loss='mse', metrics=['mae'])
        return model
    
    def train(self, X_train, y_train, X_val, y_val, epochs=100, batch_size=32):
        """Treina o modelo"""
        input_shape = (X_train.shape[1], 1)
        self.model = self.build_model(input_shape)
        
        os.makedirs(settings.ML_MODELS_DIR, exist_ok=True)
        model_path = os.path.join(settings.ML_MODELS_DIR, 'lstm_best.h5')
        
        callbacks = [
            EarlyStopping(monitor='val_loss', patience=10),
            ModelCheckpoint(
                model_path,
                monitor='val_loss',
                save_best_only=True,
                save_weights_only=False
            )
        ]
        
        history = self.model.fit(
            X_train, y_train,
            validation_data=(X_val, y_val),
            epochs=epochs,
            batch_size=batch_size,
            callbacks=callbacks,
            verbose=1
        )
        
        return history
    
    def predict(self, data, days_ahead=7):
        """Faz predições futuras"""
        if self.model is None:
            raise ValueError("Modelo não foi treinado ou carregado")
        
        # Preparar últimos dados
        last_sequence = data[-self.sequence_length:].values
        scaled_sequence = self.scaler.transform(last_sequence.reshape(-1, 1))
        
        predictions = []
        current_sequence = scaled_sequence.copy()
        
        for _ in range(days_ahead):
            # Preparar entrada
            X_input = current_sequence[-self.sequence_length:].reshape(1, self.sequence_length, 1)
            
            # Predição
            pred = self.model.predict(X_input, verbose=0)
            predictions.append(pred[0, 0])
            
            # Atualizar sequência
            current_sequence = np.append(current_sequence, pred[0, 0])
        
        # Desnormalizar
        predictions = np.array(predictions).reshape(-1, 1)
        predictions = self.scaler.inverse_transform(predictions)
        
        return predictions.flatten()
    
    def evaluate(self, X_test, y_test):
        """Avalia o modelo"""
        if self.model is None:
            raise ValueError("Modelo não foi treinado ou carregado")
        
        predictions = self.model.predict(X_test, verbose=0)
        
        # Desnormalizar
        y_test_original = self.scaler.inverse_transform(y_test.reshape(-1, 1))
        predictions_original = self.scaler.inverse_transform(predictions)
        
        from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
        
        mae = mean_absolute_error(y_test_original, predictions_original)
        mse = mean_squared_error(y_test_original, predictions_original)
        r2 = r2_score(y_test_original, predictions_original)
        
        return {
            'mae': mae,
            'mse': mse,
            'rmse': np.sqrt(mse),
            'r2_score': r2
        }
    
    def save_model(self, filepath):
        """Salva o modelo"""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        self.model.save(filepath)
    
    def load_model(self, filepath):
        """Carrega o modelo"""
        self.model = load_model(filepath)

