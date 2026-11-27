from decimal import Decimal, ROUND_HALF_UP

def to_decimal(val) -> Decimal:
    """Safely converts value to Decimal(15, 2)."""
    if val is None or val == '':
        return Decimal('0.00')
    if isinstance(val, (int, str)):
        return Decimal(str(val)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    if isinstance(val, float):
        # Convert via string representation to avoid floating point inaccuracies
        return Decimal(str(val)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    if isinstance(val, Decimal):
        return val.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    return Decimal('0.00')

def calc_doc_totals(items, include_ppn: bool = True):
    """
    Calculates subtotal, PPN (11%), and grand total using strictly Decimal arithmetic.
    Each item is expected to have 'qty' and 'price' (or attribute access).
    """
    subtotal = Decimal('0.00')
    processed_items = []

    for item in (items or []):
        if isinstance(item, dict):
            name = str(item.get('name', '')).strip()
            qty = int(item.get('qty', 1) or 1)
            price = to_decimal(item.get('price', 0))
        else:
            name = str(getattr(item, 'name', '')).strip()
            qty = int(getattr(item, 'qty', 1) or 1)
            price = to_decimal(getattr(item, 'price', 0))

        item_sub = (Decimal(str(qty)) * price).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        subtotal += item_sub

        processed_items.append({
            'name': name,
            'qty': qty,
            'price': price,
            'subtotal': item_sub
        })

    subtotal = subtotal.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    if include_ppn:
        ppn = (subtotal * Decimal('0.11')).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    else:
        ppn = Decimal('0.00')
    grand_total = (subtotal + ppn).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    return {
        'items': processed_items,
        'subtotal': subtotal,
        'ppn': ppn,
        'grand_total': grand_total
    }

def format_currency_idr(amount) -> str:
    """Format decimal amount to Indonesian Rupiah string: e.g. 'Rp 1.500.000'."""
    dec = to_decimal(amount)
    int_val = int(dec.quantize(Decimal('1'), rounding=ROUND_HALF_UP))
    # Thousands separated by dot
    formatted = f"{int_val:,}".replace(',', '.')
    return f"Rp {formatted}"

def format_currency_compact(amount) -> str:
    """Format large currency into readable compact Indonesian units: e.g. 'Rp 425 Jt' or 'Rp 1,25 M'."""
    dec = to_decimal(amount)
    float_val = float(dec)
    if float_val >= 1_000_000_000:
        val = float_val / 1_000_000_000
        return f"Rp {val:.2f}".replace('.', ',') + " M"
    if float_val >= 1_000_000:
        val = round(float_val / 1_000_000)
        return f"Rp {val} Jt"
    return format_currency_idr(dec)
