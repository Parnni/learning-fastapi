from typing import Optional

from fastapi import FastAPI, HTTPException, Path, Query
from pydantic import BaseModel, Field
from starlette import status

app = FastAPI()


class Book:
    """Stores book data."""

    id: int
    title: str
    rating: int

    def __init__(self, id, title, rating) -> None:
        self.id = id
        self.title = title
        self.rating = rating


class BookModel(BaseModel):
    """Model for book.

    - Serializes (model_dump)
    - Deserializes (when request is sent to the view)
    - Validates
    """

    id: Optional[int] = Field(default=None)
    title: str = Field(min_length=1)
    rating: int = Field(gt=0, lt=6)

    # Populate API doc with example
    model_config = {
        "json_schema_extra": {
            "example": {
                "title": "Clean Code",
                "rating": 5,
            }
        }
    }


BOOKS: list[Book] = [
    Book(1, "system design", 5),
    Book(2, "low level design", 5),
    Book(3, "ola design", "5"),
    Book(4, "uber design", 5),
    Book(5, "meta design", 5),
]


# APIs
@app.get("/books")
def get_books():
    """Gets list of books."""
    return BOOKS


@app.post("/books")
def create_book(book_data: BookModel):
    """Creates a book."""
    validated_data = book_data.model_dump()
    book = Book(**validated_data)
    BOOKS.append(book)
    return book


@app.get("/books/{book_id}", status_code=status.HTTP_200_OK)
async def get_book_details(
    book_id: int = Path(gt=0),
    book_rating: Optional[int] = Query(gt=0, lt=6, default=3),
):
    """Gets details of a book."""
    for book in BOOKS:
        if book_id == book.id or book_rating == book.rating:
            return book
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Book with ID {book_id} not found",
    )
