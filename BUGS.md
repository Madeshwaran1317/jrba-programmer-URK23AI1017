\# Billing Bugs and Fixes



| # | Function | What goes wrong | Cause in the code | Fix | How I found it |

|---|---|---|---|---|---|

| 1 | round\_up\_kg | Decimal weights were rounded down. | Used int() instead of rounding up. | Used math.ceil() and retained the minimum of 1 kg. | Added a test using 2.3 kg and confirmed the incorrect result. |

| 2 | chargeable\_weight | The lower of actual and volumetric weight was selected. | Used min() instead of max(). | Selected the higher weight before rounding. | Added tests where volumetric weight and actual weight were alternately higher. |

| 3 | parse\_amount | Currency amounts containing commas caused a ValueError. | Commas were not removed before integer conversion. | Removed commas and the Rs prefix before conversion. | Tested "Rs 1,250" and confirmed the parsing failure. |

| 4 | discount\_percent | Exact discount thresholds did not receive the correct discount. | Used > instead of >=. | Changed the comparison to >=. | Tested amounts at Rs 5,000 and Rs 20,000. |

| 5 | add\_line | Separate calls shared the same invoice-line list. | Used a mutable empty list as the default argument. | Used None as the default and created a fresh list when needed. | Called the function twice without passing a list and checked both results. |

| 6 | invoice\_total | The first invoice line was excluded from the subtotal. | The loop started at index 1. | Iterated directly over every invoice line. | Tested invoices with two lines, one line, and no lines. |

