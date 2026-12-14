
# Bug Fix Report – Billing Module

During Task 4, the billing module was tested using the Check Yourself cases and pytest. Six bugs were identified and corrected.

| No. | Function | Bug Identified | Reason | Correction | How it was identified |
|---|---|---|---|---|---|
| 1 | round_up_kg | Decimal weights were rounded down instead of up. | int() removes the decimal portion. | Used math.ceil() to round the weight up to the next whole number. | Check Yourself test with 2.3 kg. |
| 2 | chargeable_weight | The actual weight was selected instead of the higher chargeable weight. | min() was used instead of max(). | Replaced min() with max() to select the higher of actual and volumetric weight. | Checked using a parcel with 2 kg actual weight and 4.8 kg volumetric weight. |
| 3 | parse_amount | Amounts containing commas caused a conversion error. | The comma was not removed before integer conversion. | Removed commas before converting the amount using int(). | Tested with the amount "Rs 1,250". |
| 4 | discount_percent | Discounts were incorrect at the exact slab limits. | The comparison operator excluded the boundary values. | Changed > to >= to include the slab amounts. | Tested values 4999, 5000, 19999 and 20000. |
| 5 | add_line | Previous invoice lines appeared in subsequent calls. | A mutable list was used as a default argument. | Changed the default argument to None and created a new list inside the function. | Checked consecutive calls to add_line(). |
| 6 | invoice_total | The first invoice line was not included in the subtotal. | The loop started from index 1 instead of index 0. | Modified the loop to include all invoice lines. | Tested invoices containing one and multiple lines. |

## Testing Summary

Each bug was tested before and after applying its correction. Separate commits were created for all six fixes. The final project was tested using pytest, and all 89 tests passed successfully on the local system.
