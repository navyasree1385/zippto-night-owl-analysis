from pathlib import Path
import pandas as pd, matplotlib; matplotlib.use("Agg")
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, Spacer
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
if "__file__" in globals():
    H=Path(__file__).resolve().parent
else:
    cwd=Path.cwd().resolve()
    candidates=(cwd,cwd/'reports',cwd.parent/'reports')
    H=next((p for p in candidates if (p/'answers.csv').is_file()),None)
    if H is None:
        raise FileNotFoundError(f"Could not find reports/answers.csv from {cwd}")
F=Path(matplotlib.get_data_path())/'fonts'/'ttf'
pdfmetrics.registerFont(TTFont('D',str(F/'DejaVuSans.ttf'))); pdfmetrics.registerFont(TTFont('DB',str(F/'DejaVuSans-Bold.ttf')))
pdfmetrics.registerFontFamily('D',normal='D',bold='DB',italic='D',boldItalic='DB')
S=getSampleStyleSheet(); NAVY=colors.HexColor('#1B2140')
for n in ['Title','Heading2','BodyText','Bullet']:
    S[n].fontName='DB' if n in('Title','Heading2') else 'D'
    S[n].fontSize={'Title':15,'Heading2':10.5}.get(n,8.8); S[n].leading=S[n].fontSize*1.38
    if n!='Bullet': S[n].textColor=NAVY if n!='BodyText' else colors.black
P=lambda t:Paragraph(t,S['BodyText']); h=lambda t:Paragraph(t,S['Heading2'])
B=lambda items:[Paragraph(i,S['Bullet'],bulletText='•') for i in items]
def T(rows,w):
    t=Table([[P(str(c)) for c in r] for r in rows],colWidths=w,repeatRows=1)
    t.setStyle([('GRID',(0,0),(-1,-1),.4,colors.lightgrey),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#F5E2B3')),('VALIGN',(0,0),(-1,-1),'TOP')]); return t
def build(name,story): SimpleDocTemplate(str(H/name),pagesize=A4,leftMargin=42,rightMargin=42,topMargin=32 if name=='cfo_memo.pdf' else 18,bottomMargin=32 if name=='cfo_memo.pdf' else 16).build(story)

finance=[['Per order, since launch','Day','Night'],['Average order value','₹575.30','₹475.08'],['Contribution margin','₹97.17','−₹21.52'],['Refund rate','1.81%','2.72%']]
city=[['City','Night CM per order','Orders per store-night (approx.)','If all users paid the fee*'],
 ['Bengaluru','−₹1.77','45','Covers cost'],['Mumbai','−₹9.41','40','About break-even'],['Gurugram','−₹50.65','23','Loses'],['Hyderabad','−₹52.14','22','Loses']]
foot='*Extrapolation: about ₹62 per order before store cost (control group), break-even about 37 orders per store-night, volume about 7% below today. Not a tested result.'

build('cfo_memo.pdf',[Paragraph('To: CFO  |  Zippto Night Owl: modify, do not expand',S['Title']),
 P('Source data: 340,249 raw rows; the 16-week analysis window is 3 August to 22 November 2026. Night delivery launched 28 September, so night metrics cover 28 September to 22 November (8 weeks), across four cities.'),
 h('Decision: MODIFY'),P('<b>End blanket free delivery, keep night delivery in Bengaluru, run Mumbai on probation, and pause it in Gurugram and Hyderabad.</b> As run today it loses money and should not continue unchanged.'),
 h('Three strongest findings'),*B(['Across 29,343 night orders, night delivery lost <b>₹6,31,513 in 8 weeks (₹21.5218 per order, rounded to ₹21.52)</b>. Day orders earned ₹97.17 each.',
  '<b>Only 1 of 16 night stores covered its cost.</b> Gurugram and Hyderabad account for ₹5,29,276 of the net loss.',
  'The free-delivery lift in night orders <b>fell from 36.6% in week 9 to 0% in week 16</b> (8-week average 14.85%).']),
 h('Financial performance'),T(finance,[220,140,140]),Spacer(1,4),T(city,[90,105,150,160]),P(foot),
 h('Experiment (42,000 users, randomised delivery fee)'),P('Free delivery added 0.097 night orders per user (95% CI 0.067 to 0.126; p &lt; 0.001). It did not clearly add night customers (21.5% vs 21.2%, p = 0.38). Night margin per order was −₹32.91 with free delivery and −₹8.31 with the fee.'),
 h('Main risks'),*B(['Margin figures assume refunds are outside the cost-sheet formula. Deducting them in full would take night CM to about −₹34.44 per order.','Pausing cities may affect customer retention or day orders. The experiment did not test whether night delivery itself changes habits.',
  'Removing free delivery may cut volume by more than assumed.','Only 8 weeks of data, with no seasonal comparison.']),
 h('Next steps'),*B(['Now: charge the ₹25 night fee to all users.',
  'Now: pause night service in Gurugram and Hyderabad, keeping some comparable users or areas as a measured comparison where possible.',
  'Next 8 weeks: track orders per store-night, margin, refund rate and day orders of night customers.',
  'Review gate: keep a store open only if it averages at least 37 orders a night and has positive margin after store cost. Otherwise stop it.'])])

ans=pd.read_csv(H/'answers.csv')
audit=pd.read_csv(H.parent/'data/processed/cleaning_audit.csv')
for n in ['BodyText','Bullet']: S[n].fontSize=8.3; S[n].leading=11   # after the memo, so only the report changes
build('final_analysis.pdf',[Paragraph('Zippto Night Owl: final analysis',S['Title']),
 P('<b>Conclusion:</b> modify night delivery. It is contribution-margin negative, and the free-delivery effect faded to zero by week 16.'),
 h('1. Data and cleaning'),P('The source dataset contains 340,249 raw rows across the 16-week analysis window (3 August to 22 November 2026). The night-delivery launch analysis covers 28 September to 22 November (8 weeks). City and time are standardised before de-duplication. Refunds are linked to their parent order.'),
 T([['Issue','Rows affected','Method','Before','After']]+audit[['issue','affected_rows','method','rows_before','rows_after']].values.tolist(),[115,55,215,60,60]),
 h('2. Unit economics'),P('CM = 22% × (GMV − discount) + delivery fee − rider − packaging − night store cost (₹2,300 per store-night, spread over that night’s orders). All 896 store-nights are charged. Cancelled orders are excluded.'),
 P('<b>Modelling assumption on refunds:</b> the cost sheet’s net revenue formula does not include refunds, so contribution margin does not deduct them. This does not mean refunds are free: since launch they averaged ₹12.92 per night order and ₹10.42 per day order. If Zippto bore that full amount, night CM would be about −₹34.44 and day CM about ₹86.75. This is a sensitivity, not the headline.'),
 T(finance,[220,140,140]),Spacer(1,4),T(city,[90,105,150,160]),P(foot),P('By night hour, each of 00:00 to 03:59 loses about ₹21–22 per order.'),
 h('3. The 12 business questions'),T([['Q','Metric','Result','Interpretation']]+ans.values.tolist(),[22,115,200,168]),
 h('4. Experiment'),P('Unit: assigned user, including non-orderers. Welch t-tests, two-proportion z-tests, delta method for order value, Holm adjustment for secondary metrics. Night orders per user: difference 0.097 (95% CI 0.067 to 0.126). Day orders and conversion: no significant difference. Margin before store cost per user: −₹7.47 (p = 0.02; 0.14 after Holm). The difference between groups shrank over time (p &lt; 0.001).'),
 P('Balance: group size, city, signup date, past orders and past spend are similar. Pre-launch ordering differed slightly (86.8% vs 85.8%, p = 0.002); adjusting for past order counts gives the same night-order result.'),
 h('5. Recommendations and limitations'),P('See the CFO memo. Only the fee was randomised. Users share stores and riders. Night and day on-time figures use different promises (15 and 10 minutes). City-closure and fee-for-all effects are extrapolations.'),
 h('6. AI Assistance, My Contribution and Validation'),
 P('<b>Where AI assisted:</b> AI tools were used as development support for data profiling, cleaning logic, SQL queries, statistical analysis, dashboard development and report preparation.'),
 P('<b>My role:</b> I reviewed the analysis, examined the business metrics, checked the cleaning decisions against the dataset and cost sheet, and tested the dashboard and its filters. I also reviewed the generated results before using them in the final report.'),
 P('<b>Validation and corrections:</b>'),*B(['Compared the 12 business question results calculated using SQL and Python.',
  'Recomputed contribution margin to cross-check the calculations.',
  'Compared selected dashboard metrics with notebook results.',
  'A timezone check found 3,568 non-refund, non-test source rows whose unconverted UTC clock time looked like a pre-launch night order (00:00–03:59). After adding 5 hours 30 minutes to UTC timestamps, zero rows met both conditions. This does not mean orders disappeared: conversion moved these rows out of the pre-launch night window. The earlier AI figure of 1,473 was actually the post-conversion refund-row count, not a night-order count.',
  'Corrected the store-cost allocation after reviewing the cost sheet, which specified a cost per store-night rather than an equal allocation across all night orders.']),
 P('AI-assisted outputs were reviewed and tested, but they should not be treated as automatically correct. Final conclusions were based on the corrected analysis and the assignment data.')])
