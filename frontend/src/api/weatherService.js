import axios from "axios";

const API_URL = "http://127.0.0.1:5000/predict"; // Flask backend endpoint

export const getWeatherPrediction = async (data) => {
  const response = await axios.post(API_URL, data);
  return response.data;
};
