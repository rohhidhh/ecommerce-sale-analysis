# E-commerce Sales Analysis

Analysis of about 100,000 orders from the Brazilian e-commerce marketplace Olist (2016 to 2018), covering sales, customers, products, payments and delivery.

## Key Findings
- **Sales:** 99,441 orders and about R$16.0 million in payments, with an average order value of R$160.99.
- **Peak month:** November 2017, with 7,544 orders and about R$1.19 million.
- **Top categories by item revenue:** health and beauty (R$1.26M), watches and gifts (R$1.21M), and bed, bath and table (R$1.04M).
- **Payments:** credit cards make up about 74% of payment records, followed by boleto at 19%.
- **Location:** São Paulo state has about 42% of customers and the most revenue (about R$6.0M).
- **Delivery:** orders took 12.1 days on average (8.3 in São Paulo, 29.0 in Roraima), and 6.8% of delivered orders were late.
- **Loyalty:** only 3.1% of customers ordered more than once.

## Charts
![Monthly revenue](images/monthly_revenue.png)

![Top 10 product categories by revenue](images/top_categories.png)

## Tools Used
- Python (Pandas, NumPy, Matplotlib)
- SQL (MySQL)
- Jupyter Notebook

## Database Relationships
![Database relationships](images/database_relationship.png)

## Project Files
- `ecommerce_analysis.ipynb`: data cleaning, analysis and charts
- `sql/ecommerce_analysis.sql`: SQL queries
- `images/`: charts and database diagram
- `requirements.txt`: Python libraries needed

## Dataset
[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) on Kaggle. The original dataset files are not included in this repository.
