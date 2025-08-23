# 📦 Logistics Deliveries Analytics Dashboard

A comprehensive, interactive Streamlit-based analytics dashboard for logistics and delivery operations. This application provides real-time insights, performance tracking, and customer analytics to optimize delivery operations and improve business decision-making.

## 🚀 Overview

The Logistics Deliveries Analytics Dashboard transforms raw delivery data into actionable insights through interactive visualizations, advanced customer segmentation, and comprehensive performance metrics. Built with Streamlit and Plotly, it offers a user-friendly interface for logistics managers, operations teams, and business analysts.

## ✨ Key Features

### 📊 **Interactive Data Analytics**
- **Real-time Dashboard**: Live performance metrics and KPI tracking
- **Dynamic Filtering**: Filter by date range, cities, delivery status, and business types
- **Smart Data Processing**: Automatic data cleaning and validation
- **Multiple Data Sources**: Support for deliveries data and customer address books

### 📈 **Advanced Visualizations**
- **City Performance Maps**: Geographic distribution of orders and performance
- **Time Series Analysis**: Delivery trends and patterns over time
- **Status Distribution**: Visual breakdown of delivery statuses
- **Weight Distribution**: Shipment weight analysis and patterns
- **Interactive Charts**: Hover details, zoom, and pan capabilities

### 🎯 **Customer Intelligence**
- **RFM Analysis**: Customer segmentation (Recency, Frequency, Monetary)
- **Customer Lifecycle**: Identify VIP, Regular, Lost, and Developing customers
- **Performance Tracking**: Individual customer delivery success rates
- **Geographic Analysis**: Customer distribution by regions and cities

### 🌍 **Multilingual Support**
- **Arabic Translation**: Automatic translation of Arabic rejection reasons
- **Localized Interface**: Support for Arabic text processing
- **Cultural Adaptation**: Proper handling of RTL text and regional formats

### 📋 **Comprehensive Reporting**
- **Executive Summary**: High-level KPIs and performance indicators
- **Detailed Analytics**: Drill-down capabilities for in-depth analysis
- **Export Capabilities**: Data export for further analysis
- **Performance Insights**: Automated insights and recommendations

### 🔍 **Smart Filtering & Search**
- **Multi-dimensional Filtering**: Combine multiple filter criteria
- **Case-insensitive Search**: Robust text matching and search
- **Date Range Selection**: Flexible temporal analysis
- **Active Filter Display**: Clear indication of applied filters

## 🛠️ Tech Stack

### **Frontend Framework**
- **Streamlit**: Interactive web application framework
- **HTML/CSS**: Custom styling and layout enhancements

### **Data Processing**
- **Pandas**: Data manipulation and analysis
- **NumPy**: Numerical computing and array operations

### **Visualization**
- **Plotly Express**: Rapid interactive chart creation
- **Plotly Graph Objects**: Advanced customized visualizations
- **Plotly Subplots**: Multi-chart dashboard layouts

### **Data Handling**
- **CSV Processing**: Robust file upload and parsing
- **DateTime Processing**: Advanced temporal data handling
- **Data Validation**: Automatic error detection and correction

### **Performance Optimization**
- **Streamlit Caching**: `@st.cache_data` for optimized performance
- **Memory Management**: Efficient data processing and storage
- **Lazy Loading**: On-demand data processing

## 📋 Prerequisites

- Python 3.7 or higher
- Modern web browser (Chrome, Firefox, Safari, Edge)
- Internet connection for initial setup

## 🚀 Installation & Setup

### 1. **Clone or Download the Project**
```bash
# If using git
git clone <repository-url>
cd logistics-dashboard

# Or download and extract the project files
```

### 2. **Install Dependencies**
```bash
# Install required Python packages
pip install streamlit pandas plotly numpy
```

### 3. **Configure Streamlit**
Create a `.streamlit` directory and `config.toml` file:
```bash
mkdir .streamlit
```

Add the following to `.streamlit/config.toml`:
```toml
[server]
headless = true
address = "0.0.0.0"
port = 5000
```

### 4. **Run the Application**
```bash
streamlit run app.py --server.port 5000
```

### 5. **Access the Dashboard**
Open your web browser and navigate to:
- Local: `http://localhost:5000`
- Network: `http://0.0.0.0:5000`

## 📁 Data Requirements

### **Primary Deliveries Data (Required)**
Your CSV file should contain the following columns:

| Column Name | Data Type | Description |
|-------------|-----------|-------------|
| `Waybill` | String | Unique order identifier |
| `Receiver Code` | String | Customer/receiver identifier |
| `Delivery City` | String | Destination city |
| `Current Status` | String | Order status (DELIVERED, PLANNED, etc.) |
| `Create Time` | DateTime | Order creation timestamp |
| `Last Update` | DateTime | Last status update |
| `Delivery Date` | DateTime | Actual delivery date |
| `Weight` | Numeric | Shipment weight |
| `No of Pieces` | Numeric | Number of items |
| `Actual Delivered QTY` | Numeric | Items successfully delivered |
| `Rejected QTY` | Numeric | Items returned/rejected |
| `Business Type` | String | Customer business category |

### **Address Book Data (Optional)**
For enhanced customer analytics:

| Column Name | Data Type | Description |
|-------------|-----------|-------------|
| `code` | String | Customer code (matches Receiver Code) |
| `name` | String | Customer name |
| `location.address` | String | Full address |
| `location.city` | String | City |
| `location.region` | String | Region/state |

### **Data Format Requirements**
- **File Format**: CSV with UTF-8 encoding
- **Date Format**: Any standard format (YYYY-MM-DD, DD/MM/YYYY, etc.)
- **Number Format**: Decimal or integer values
- **Text Encoding**: UTF-8 (supports Arabic and special characters)

## 🎯 How to Use

### **1. Upload Your Data**
1. Click "Choose deliveries CSV file" and select your main data file
2. Optionally upload address book data for enhanced customer information
3. The system will automatically process and validate your data

### **2. Apply Filters**
Use the sidebar filters to focus your analysis:
- **Date Range**: Select specific time periods
- **Cities**: Choose one or multiple cities
- **Delivery Status**: Filter by order status
- **Business Type**: Analyze specific customer segments

### **3. Explore Dashboards**
Navigate through different sections:
- **Performance Dashboard**: Overall KPIs and metrics
- **City Analytics**: Geographic performance analysis
- **Customer Intelligence**: RFM analysis and segmentation
- **Trend Analysis**: Time-based patterns and insights

### **4. Interpret Results**
- **Green Metrics**: Positive performance indicators
- **Red Metrics**: Areas requiring attention
- **Interactive Charts**: Click, hover, and zoom for details
- **Insights Section**: Automated recommendations and findings

## 📊 Dashboard Features

### **Performance Metrics**
- **Total Orders**: Complete order count
- **Delivery Success Rate**: Percentage of successful deliveries
- **Total Weight**: Sum of all shipments
- **Return Rate**: Percentage of returned items
- **Cities Served**: Geographic reach

### **Customer Segmentation**
- **VIP Customers**: High frequency, recent orders
- **Regular Customers**: Consistent, reliable customers
- **Recent New Customers**: New but not frequent yet
- **Inactive Frequent Customers**: Previously active, now quiet
- **Lost Customers**: Haven't ordered recently
- **Occasional Customers**: Recent but infrequent orders
- **Developing Customers**: Potential growth opportunities

### **Visual Analytics**
- **Geographic Distribution**: Orders by city/region
- **Status Breakdown**: Delivery status distribution
- **Time Trends**: Performance over time
- **Weight Analysis**: Shipment size patterns
- **Customer Performance**: Individual customer metrics

## 🔧 Troubleshooting

### **Common Issues**

**Data Upload Errors**
- Ensure CSV file is properly formatted
- Check for special characters in column names
- Verify date formats are consistent

**Empty Dashboard**
- Check filter settings
- Ensure date range includes your data period
- Verify city names match exactly (case-sensitive)

**Performance Issues**
- Reduce data size for initial testing
- Clear browser cache
- Check available memory

**Missing Visualizations**
- Ensure required columns are present
- Check for sufficient data points
- Verify filter combinations aren't too restrictive

### **Support**
If you encounter issues:
1. Check the error messages in the dashboard
2. Verify your data format matches requirements
3. Try with a smaller sample dataset first
4. Check browser console for JavaScript errors

## 🚀 Advanced Features

### **RFM Analysis Requirements**
- Minimum 10 delivered orders
- Minimum 5 unique customers
- Valid delivery dates

### **Address Book Integration**
- Enhances customer information
- Provides geographic insights
- Enables advanced customer analytics

### **Arabic Language Support**
- Automatic translation of rejection reasons
- Proper handling of Arabic text
- RTL text support in visualizations

## 📈 Performance Optimization

The dashboard includes several optimization features:
- **Data Caching**: Automatic caching of processed data
- **Lazy Loading**: On-demand chart generation
- **Memory Management**: Efficient data structures
- **Progressive Loading**: Staged data processing

## 🔄 Updates and Maintenance

To update the dashboard:
1. Download the latest version
2. Replace the `app.py` file
3. Install any new dependencies
4. Restart the Streamlit server

## 📄 License

This project is designed for business intelligence and analytics purposes. Please ensure compliance with your organization's data privacy and security policies when uploading sensitive business data.

---

**Built with ❤️ using Streamlit and Plotly**

For technical support or feature requests, please refer to the documentation or contact your system administrator.