from langchain.tools import tool, ToolRuntime
from app.agents.support.context import AgentContext
from app.repositories import product_repository
from app.db.enums import ProductCategory

@tool
async def search_products(
    runtime: ToolRuntime[AgentContext],
    search: str = "",
    category: ProductCategory | None = None,
) -> dict:
    """
Search products currently available for sale in the store.

When to use:
- When a customer asks what products are available.
- When a customer asks about product prices.
- When a customer asks whether the store sells a particular product, brand, or model.

How to search:
- If the customer mentions only a product type (earphones, phone, laptop):
  - Leave search as an empty string ("").
  - Use category to filter by the corresponding product category.
  - Example: "Do you sell earphones?" -> search="", category=ProductCategory.AUDIO.

- If the customer mentions a brand or model (Samsung, boAt, Galaxy S24):
  - Put the brand or model in search.
  - Also provide category if the customer mentions a product type.
  - Example: "Do you sell Samsung phones?" -> search="Samsung", category=ProductCategory.PHONE.
  - Example: "Do you sell boAt products?" -> search="boAt", category=None.

- If the customer mentions both a brand and a product type:
  - Use the brand/model as the search keyword.
  - Use the product type to determine category.

- Use short, relevant keywords in search.
  Example: "samsung", "boAt", "Galaxy S24".
- Never pass the complete customer question as the search term.
- If no product type is mentioned, leave category as None.

Important:
- These are products currently active and available for sale in the store.
- Prices are current store prices returned by the database.
- Prices are provided in paise. 100 paise = ₹1.
- Never invent products, prices, availability, or discounts.
- Only report information returned by this tool.
- If no matching products are found, inform the customer politely.
"""

    async with runtime.context.session_factory() as session:
        products = await product_repository.search_products(session, search, category)

        if not products:
            return {
                "results": [],
                "message": "no_matching_products"
            }

        return {
            "results": 
                [
                    {
                        "name": p.name,
                        "category": p.category.value,
                        "price_paise": p.price_paise
                    } for p in products
            ]
                        
        }
            
