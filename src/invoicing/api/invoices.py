from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse
from jinja2 import Environment, FileSystemLoader, select_autoescape
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from ..auth import login_required
from ..db import get_db
from ..models import Invoice, User

router = APIRouter(tags=["invoices"])

_templates = Environment(
    loader=FileSystemLoader(Path(__file__).resolve().parent.parent / "templates"),
    autoescape=select_autoescape(["html"]),
)


class OrganizationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str


class InvoiceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    organization: OrganizationOut
    customer_name: str
    amount: str
    currency: str
    status: str
    notes: str
    pay_url: str


class InvoiceUpdate(BaseModel):
    notes: str | None = None
    pay_url: str | None = None


@router.get("/invoices", response_model=list[InvoiceOut])
def list_invoices(user: User = Depends(login_required), db: Session = Depends(get_db)):
    return db.query(Invoice).filter_by(org_id=user.org_id).order_by(Invoice.id).all()


@router.get("/invoices/{invoice_id}", response_model=InvoiceOut)
def get_invoice(invoice_id: str, user: User = Depends(login_required), db: Session = Depends(get_db)):
    # Scope by org as well as id: another organisation's invoice must look exactly like a missing one.
    invoice = db.query(Invoice).filter_by(id=invoice_id, org_id=user.org_id).one_or_none()
    if invoice is None:
        raise HTTPException(404, "Invoice not found")
    return invoice


@router.patch("/invoices/{invoice_id}", response_model=InvoiceOut)
def update_invoice(
    invoice_id: str,
    body: InvoiceUpdate,
    user: User = Depends(login_required),
    db: Session = Depends(get_db),
):
    invoice = db.query(Invoice).filter_by(id=invoice_id, org_id=user.org_id).one_or_none()
    if invoice is None:
        raise HTTPException(404, "Invoice not found")
    if body.notes is not None:
        invoice.notes = body.notes
    if body.pay_url is not None:
        invoice.pay_url = body.pay_url
    db.commit()
    return invoice


@router.get("/invoices/{invoice_id}/view", response_class=HTMLResponse)
def view_invoice(invoice_id: str, user: User = Depends(login_required), db: Session = Depends(get_db)):
    invoice = db.query(Invoice).filter_by(id=invoice_id, org_id=user.org_id).one_or_none()
    if invoice is None:
        raise HTTPException(404, "Invoice not found")
    return _templates.get_template("invoice.html").render(invoice=invoice)
