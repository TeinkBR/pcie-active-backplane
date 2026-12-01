"""LCSC part numbers for the rev B BOM, looked up on jlcpcb.com/parts by exact MPN on 2026-12-01.
(value, footprint suffix) -> (MPN, LCSC, JLC library type). Used by fab_outputs.py to build the JLC BOM.
A None LCSC means JLC does not stock it: hand-solder or consign (listed in fab/revB/README.md)."""
R = {
    '4.7k': ('UNI-ROYAL 0603WAF4701T5E', 'C23162', 'Basic'),
    '100k 1%': ('UNI-ROYAL 0603WAF1003T5E', 'C25803', 'Basic'),
    '43.2k 1%': ('UNI-ROYAL 0603WAF4322T5E', 'C23053', 'Extended'),
    '10k': ('UNI-ROYAL 0603WAF1002T5E', 'C25804', 'Basic'),
    '10k 1%': ('UNI-ROYAL 0603WAF1002T5E', 'C25804', 'Basic'),
    '33': ('UNI-ROYAL 0603WAF330JT5E', 'C23140', 'Basic'),
    '49.9 1%': ('UNI-ROYAL 0603WAF499JT5E', 'C23185', 'Basic'),
    '1k': ('UNI-ROYAL 0603WAF1001T5E', 'C21190', 'Basic'),
    '76.8k 1%': ('UNI-ROYAL 0603WAF7682T5E', 'C23107', 'Extended'),
    '191 1%': ('UNI-ROYAL 0603WAF1910T5E', 'C25186', 'Extended'),
    '1.05k 1%': ('UNI-ROYAL 0603WAF1051T5E', 'C22832', 'Extended'),
    '205 1%': ('UNI-ROYAL 0603WAF2050T5E', 'C23014', 'Extended'),
    '2.2k': ('UNI-ROYAL 0603WAF2201T5E', 'C4190', 'Basic'),
    '499k 1%': ('UNI-ROYAL 0603WAF4993T5E', 'C26751', 'Extended'),
    '200k 1%': ('UNI-ROYAL 0603WAF2003T5E', 'C25811', 'Basic'),
    '124k 1%': ('UNI-ROYAL 0603WAF1243T5E', 'C22788', 'Extended'),
    '66.5k 1%': ('UNI-ROYAL 0603WAF6652T5E', 'C23225', 'Extended'),
    '0': ('UNI-ROYAL 0603WAF0000T5E', 'C21189', 'Basic'),
}
