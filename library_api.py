"""
Limkokwing Library Management System - API Simulation
"""
import asyncio
import json
from datetime import datetime, timedelta
from typing import Optional

# ── Data Store ────────────────────────────────────────────────────────────────
BOOKS: dict[str, dict] = {
    "B001": {"title": "Python Crash Course",    "author": "Eric Matthes",    "available": True},
    "B002": {"title": "Clean Code",             "author": "Robert C. Martin","available": True},
    "B003": {"title": "Design Patterns",        "author": "Gang of Four",    "available": False},
}

BORROWED: dict[str, dict] = {
    "B003": {"user_id": "U099", "due_date": (datetime.now() - timedelta(days=6)).isoformat()}
}

FINE_PER_DAY: float = 0.50

# ── Endpoints ─────────────────────────────────────────────────────────────────
async def get_books(category: Optional[str] = None) -> dict:
    """GET /books — search catalogue"""
    await asyncio.sleep(0.05)
    results = [b for b in BOOKS.values() if not category or category.lower() in b["title"].lower()]
    return {"status": 200, "count": len(results), "books": results}

async def post_borrow(book_id: str, user_id: str) -> dict:
    """POST /borrow — borrow a book"""
    await asyncio.sleep(0.08)
    if book_id not in BOOKS:
        return {"status": 404, "error": "Book not found."}
    if not BOOKS[book_id]["available"]:
        return {"status": 409, "error": f"'{BOOKS[book_id]['title']}' is unavailable."}
    due = datetime.now() + timedelta(days=14)
    BOOKS[book_id]["available"] = False
    BORROWED[book_id] = {"user_id": user_id, "due_date": due.isoformat()}
    return {"status": 200, "message": "Borrowed.", "due_date": due.strftime("%Y-%m-%d")}

async def post_return(book_id: str, user_id: str) -> dict:
    """POST /return — return a book"""
    await asyncio.sleep(0.06)
    if book_id not in BORROWED:
        return {"status": 400, "error": "Book not currently borrowed."}
    days = max(0, (datetime.now() - datetime.fromisoformat(BORROWED[book_id]["due_date"])).days)
    BOOKS[book_id]["available"] = True
    del BORROWED[book_id]
    return {"status": 200, "message": "Returned.", "overdue_days": days, "fine_myr": round(days * FINE_PER_DAY, 2)}

async def get_overdue() -> dict:
    """GET /overdue — list overdue books"""
    await asyncio.sleep(0.04)
    records = [
        {"book_id": bid, "title": BOOKS[bid]["title"], "user_id": r["user_id"],
         "overdue_days": max(0,(datetime.now()-datetime.fromisoformat(r["due_date"])).days),
         "fine_myr": round(max(0,(datetime.now()-datetime.fromisoformat(r["due_date"])).days) * FINE_PER_DAY, 2)}
        for bid, r in BORROWED.items()
        if (datetime.now() - datetime.fromisoformat(r["due_date"])).days > 0
    ]
    return {"status": 200, "total_overdue": len(records), "records": records}

# ── Simulation ────────────────────────────────────────────────────────────────
async def main() -> None:
    print("=== Limkokwing Library API Simulation ===\n")

    print("[1] GET /books")
    print(json.dumps(await get_books(), indent=2))

    print("\n[2] Concurrent borrows (3 users)")
    results = await asyncio.gather(
        post_borrow("B001", "U101"),   # Alice — should succeed
        post_borrow("B002", "U102"),   # Bob   — should succeed
        post_borrow("B001", "U103"),   # Charlie — conflict!
    )
    for r in results:
        print(json.dumps(r, indent=2))

    print("\n[3] GET /overdue")
    print(json.dumps(await get_overdue(), indent=2))

    print("\n[4] POST /return  (U101 returns B001)")
    print(json.dumps(await post_return("B001", "U101"), indent=2))

if __name__ == "__main__":
    asyncio.run(main())
