# Database Setup

## Create Database

```bash
mysql -u root -p < database/schema.sql
```

## Update .env

```
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=food_nutrition_db
```

## Tables

- **foods**: Main food catalog (name, brand, category, serving info)
- **macronutrients**: Calories, protein, carbs, fats, fiber, sugar, etc.
- **micronutrients**: Vitamins and minerals
- **data_sources**: Scraping metadata (URL, model, timestamp)

## Extraction Rules

- Only extracts explicitly stated values
- Uses NULL for missing data (no estimation)
- All values normalized to per 100g/100ml
