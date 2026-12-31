-- Workspace is the randomization unit. Keep non-converters in the denominator.
WITH flags AS (
 SELECT w.*, MAX(CASE WHEN event='import' AND day<7 THEN 1 ELSE 0 END) imported,
 MAX(CASE WHEN event='share' AND day<7 THEN 1 ELSE 0 END) activated,
 MAX(CASE WHEN event='subscribe' AND day<30 THEN 1 ELSE 0 END) paid,
 MAX(CASE WHEN event='ticket' AND day<7 THEN 1 ELSE 0 END) ticket,
 MAX(CASE WHEN event='use' AND day BETWEEN 7 AND 13 THEN 1 ELSE 0 END) week1,
 MAX(CASE WHEN event='use' AND day BETWEEN 14 AND 20 THEN 1 ELSE 0 END) week2,
 MAX(CASE WHEN event='use' AND day BETWEEN 21 AND 27 THEN 1 ELSE 0 END) week3,
 MAX(CASE WHEN event='use' AND day BETWEEN 28 AND 34 THEN 1 ELSE 0 END) week4
 FROM workspaces w LEFT JOIN events e USING(account)
 WHERE date(signup,'+34 days') <= '2026-08-05'
 GROUP BY w.account,w.signup,w.segment,w.channel,w.arm
)
SELECT *,substr(signup,1,7) AS cohort FROM flags ORDER BY account;
