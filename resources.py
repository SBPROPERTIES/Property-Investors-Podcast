"""Interactive tools and original worked examples. Keep defaults aligned with app.js."""

tools = {
    "rental": (
        "buy-to-let-yield",
        "Buy-to-let yield and cash flow calculator",
        "Estimate annual rental yield, monthly cash flow and the return on your deposit, fees and improvements.",
        "Divide twelve months of advertised rent by the purchase price for gross yield. For cash flow, allow for empty months and deduct the management percentage from collected rent. Then subtract ongoing costs and interest. The cash return uses your initial funds as its denominator.",
        "£120,000 purchase and £900 monthly rent",
        "At full occupancy the example produces £10,800 of gross rent a year, or 9%. One empty month reduces rent to £9,900. Take off £990 management, £1,680 other costs and £4,500 interest. The remaining £2,730 is £227.50 a month, before tax.",
        [
            (
                "What rent would cover my costs?",
                "Add monthly interest to operating costs. Divide by the fraction you keep after management and adjust for empty months. At the example settings, about £624.25 of advertised monthly rent covers those costs.",
            ),
            (
                "What goes in other monthly costs?",
                "Include insurance, repairs, service charges and landlord-paid bills. Convert annual bills to monthly amounts. Keep one-off legal or furnishing costs in the upfront field.",
            ),
        ],
        1,
    ),
    "loan": (
        "mortgage-repayments",
        "Mortgage repayment and interest-only calculator",
        "Compare monthly payments and see the balance that would remain at the end of an interest-only term.",
        "The repayment calculation uses equal monthly payments at a constant interest rate over the full term. The interest-only calculation multiplies the balance by the annual rate and divides by twelve. It assumes you make no capital repayments.",
        "What a one-point rate increase costs",
        "On a £150,000 interest-only loan, 5% costs £625 per month. At 6% that rises to £750. Over a two-year period the extra cost is £3,000. For a repayment loan, enter the remaining term rather than starting a fresh term.",
        [
            (
                "Does the payment include product fees?",
                "Only if you include the fee in the amount borrowed. For a fee paid in cash, add it separately to your comparison.",
            ),
            (
                "How do I compare two fixed periods?",
                "Use the same balance and remaining term for both. Compare payments, fees and the remaining balance over the time you expect to keep each loan. The full-term interest shown assumes the rate stays fixed.",
            ),
        ],
        4,
    ),
    "recycle": (
        "brrr-refinance",
        "BRRR refinance calculator",
        "Find the cash left in a buy, refurbish, refinance and rent project after repaying existing borrowing.",
        "Multiply the new valuation by the proposed loan-to-value percentage. Deduct the existing loan for the amount released. Subtract new borrowing from the purchase price plus project costs to see how much of your own cash is still committed.",
        "How a valuation changes the next purchase",
        "A £100,000 purchase with £25,000 of costs and a £160,000 valuation leaves £5,000 committed at 75% loan to value. Reduce the valuation to £145,000 and the new loan falls to £108,750. That leaves £16,250 committed, a difference of £11,250.",
        [
            (
                "What valuation recovers all my cash?",
                "Divide total project costs including purchase by the proposed loan-to-value fraction. At £125,000 total and 75%, the valuation would need to be about £166,667 before any other lender limits.",
            ),
            (
                "Can the cash left in the deal be negative?",
                "Yes, when new borrowing exceeds the original total cost. You still owe the new balance. Check rent cover, fees and actual lending terms before planning another purchase.",
            ),
        ],
        4,
    ),
    "sale": (
        "house-sale-proceeds",
        "House sale proceeds calculator for Scotland",
        "Compare an estate agent sale with a direct cash offer. See the difference after costs, extra waiting time and your mortgage payoff.",
        "For a marketed sale include agency fees with VAT, legal work, Home Report costs where applicable and any repairs you plan to complete. For a direct offer include every deduction you will pay. Add only the extra months of waiting to the marketed route.",
        "What cash offer would leave the same amount?",
        "A £165,000 marketed sale less £3,000 of fees and £2,100 of extra holding costs leaves £159,900 before mortgage repayment. With £900 of direct sale costs, the equivalent direct offer is £160,800. The same mortgage payoff on both routes cancels out of the comparison.",
        [
            (
                "Should I include the whole monthly mortgage payment?",
                "For a cost comparison, include the interest. Repaying principal changes the balance you owe. Use a current redemption estimate and adjust for any difference in exit charges between the two dates.",
            ),
            (
                "What if a buyer reduces the price?",
                "Replace the first offer with the revised written figure and add any new deductions. Ask your Scottish solicitor about the terms and timing before committing.",
            ),
        ],
        0,
    ),
    "flip": (
        "property-flip-profit",
        "Property flip profit calculator",
        "Work backwards from a resale estimate to a break-even price and a purchase ceiling for your target profit.",
        "Add purchase price, acquisition costs, building work, borrowing costs and selling fees. Include the monthly cost of holding the property for the full project. Deduct this total from the expected sale price. The margin uses the sale price as its denominator.",
        "The impact of a slow resale",
        "A £110,000 purchase, £25,000 of works, £12,000 of other costs and six months at £800 cost £151,800 in total. Reselling for £170,000 leaves £18,200. A further three months reduces the result by £2,400, even if the price holds.",
        [
            (
                "Where do I enter finance charges?",
                "Put one-off arrangement and exit fees into other costs. Put interest in the monthly field or include rolled-up interest in other costs once. Avoid counting the same charge twice.",
            ),
            (
                "Is the offer ceiling a valuation?",
                "It is the amount left after costs and your target profit. Recalculate purchase taxes and borrowing charges at that price. Check the resale estimate against completed sales.",
            ),
        ],
        2,
    ),
}


def toolurl(k):
    return "calculators/" + tools[k][0] + "/"


def tool_for(v):
    t = v["t"].lower()
    if any(
        word in t
        for word in [
            "selling",
            "sell my",
            "sell your",
            "sell a",
            "house sale",
            "pricing your",
            "estate agent valuation",
            "cash offer",
            "downsizing",
            "sell house",
        ]
    ):
        return "sale"
    if "BRRR" in v["tags"]:
        return "recycle"
    if set(v["tags"]) & {"Flipping", "Development", "Auctions"}:
        return "flip"
    if "Finance" in v["tags"] and any(
        word in t
        for word in (
            "mortgage",
            "lending",
            "interest",
            "loan",
            "borrow",
            "financ",
            "bridg",
            "rate cut",
            "rate rise",
        )
    ):
        return "loan"
    if set(v["tags"]) & {"Buy to let", "HMOs"}:
        return "rental"
    return ""
