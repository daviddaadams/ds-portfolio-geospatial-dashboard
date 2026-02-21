# Geospatial Analysis Dashboard

A portfolio-quality data science project demonstrating geospatial analysis, interactive mapping, and data visualization using Python.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![GeoPandas](https://img.shields.io/badge/GeoPandas-0.14+-green)
![Plotly](https://img.shields.io/badge/Plotly-Dash-red)

## 🎯 Project Overview

This project demonstrates how to build an interactive geospatial analysis dashboard for real estate and demographic data. It showcases skills in:

- **GeoPandas**: Spatial data manipulation and analysis
- **Folium**: Interactive web mapping
- **Plotly Dash**: Building data science web applications
- **Spatial Operations**: Buffer zones, distance calculations, spatial joins
- **Data Visualization**: Statistical graphics and interactive charts

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/daviddaadams/ds-portfolio-geospatial-dashboard.git
cd ds-portfolio-geospatial-dashboard

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Run the Dashboard

```bash
python src/app.py
```

Open [http://127.0.0.1:8050](http://127.0.0.1:8050) in your browser.

### Run the Notebook

```bash
jupyter notebook notebooks/exploration.ipynb
```

## 📁 Project Structure

```
ds-portfolio-geospatial-dashboard/
├── README.md              # This file
├── LEARN.md               # Educational companion
├── requirements.txt       # Python dependencies
├── src/
│   ├── __init__.py
│   ├── app.py            # Plotly Dash application
│   └── data_utils.py     # Geospatial utilities
├── data/
│   └── us_cities.csv     # Sample US cities dataset
├── notebooks/
│   └── exploration.ipynb # EDA notebook
└── results/
    └── *.png             # Generated visualizations
```

## 🗺️ Features

### Interactive Dashboard

- **Scatter Map**: Points sized and colored by selected metric
- **Choropleth Map**: State-level aggregation visualization
- **Metric Selector**: Switch between population, income, cost of living
- **State Filter**: Focus on specific states
- **Real-time Statistics**: Dynamic summary tables

### Geospatial Analysis

- Coordinate Reference System (CRS) transformations
- Spatial joins (points to polygons)
- Buffer zone creation
- Distance calculations
- Accessibility scoring

## 📊 Sample Data

The project includes data for 20 major US cities with:
- Population
- Median income
- Cost of living index

## 🛠️ Tech Stack

| Library | Purpose |
|---------|---------|
| GeoPandas | Geospatial data manipulation |
| Shapely | Geometric operations |
| Folium | Interactive maps |
| Plotly Dash | Web application framework |
| Plotly | Statistical visualization |
| Pandas | Data manipulation |
| Matplotlib/Seaborn | Static visualization |

## 📚 Learning Resources

See [LEARN.md](./LEARN.md) for:
- Geospatial fundamentals
- CRS explained
- Spatial operations deep dive
- Interview questions
- Further reading

## 💼 Portfolio-Ready Features

- Clean, documented code
- Modular architecture
- Comprehensive LEARN.md companion
- Interactive visualization
- Real-world use case (real estate analytics)
- Professional README

## 🔗 Related Projects

- [Customer Churn Predictor](https://github.com/daviddaadams/ds-portfolio-churn)
- [Stock Price Forecaster](https://github.com/daviddaadams/ds-portfolio-stocks)
- [Sentiment Analysis API](https://github.com/daviddaadams/ds-portfolio-sentiment)

## 📄 License

MIT License - feel free to use for your portfolio!

---

Built with ❤️ for portfolio demonstration
