from fastapi import APIRouter, HTTPException, Depends
import httpx
import os

router = APIRouter()

# It's a good practice to load the API key from environment variables
ALPHA_VANTAGE_API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY", "demo") # Using 'demo' as a fallback

@router.get("/stocks/query/{symbol}", tags=["stocks"])
async def get_stock_price(symbol: str):
    """
    Fetches the latest stock price for a given symbol from Alpha Vantage.
    """
    params = {
        "function": "TIME_SERIES_INTRADAY",
        "symbol": symbol,
        "interval": "5min",
        "apikey": ALPHA_VANTAGE_API_KEY,
    }
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get("https://www.alphavantage.co/query", params=params)
            response.raise_for_status()
            data = response.json()

            if "Note" in data:
                raise HTTPException(status_code=503, detail=f"External API limit reached: {data['Note']}")

            time_series = data.get("Time Series (5min)")
            if not time_series:
                error_message = data.get("Error Message", "Stock data not found.")
                raise HTTPException(status_code=404, detail=error_message)

            latest_timestamp = next(iter(time_series))
            latest_data = time_series[latest_timestamp]
            price = float(latest_data["4. close"])
            
            return {"symbol": symbol, "price": price}
        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=e.response.status_code, detail="Error fetching data from external API.")
        except (KeyError, StopIteration):
            raise HTTPException(status_code=500, detail="Failed to parse response from external API.")
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

@router.get("/stocks/search/{keywords}", tags=["stocks"])
async def search_stock_symbols(keywords: str):
    """
    Searches for stock symbols matching the given keywords from Alpha Vantage.
    """
    params = {
        "function": "SYMBOL_SEARCH",
        "keywords": keywords,
        "apikey": ALPHA_VANTAGE_API_KEY,
    }
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36"
    }
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get("https://www.alphavantage.co/query", params=params, headers=headers)
            response.raise_for_status()
            data = response.json()

            if "Note" in data or "Information" in data:
                error_message = data.get("Note") or data.get("Information")
                raise HTTPException(status_code=503, detail=f"External API limit reached: {error_message}")

            best_matches = data.get("bestMatches")
            if not best_matches:
                return []

            return [{"symbol": match["1. symbol"], "name": match["2. name"]} for match in best_matches]

        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=e.response.status_code, detail="Error fetching data from external API.")
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
