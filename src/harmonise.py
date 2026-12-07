"""Harmonise reviewed Q1 2024/2025 extraction CSVs; preserve raw cells and provenance."""
import argparse
import csv
import io
import re
from pathlib import Path
from zipfile import ZipFile
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MAP = {
    2024: [(46,1,'profit_loss','KES'),(59,14,'gross_premium','KES'),(60,15,'market_share','pct'),(61,16,'claims_paid','KES'),(62,17,'claims_incurred','KES'),(63,18,'reported_claims_ratio','pct'),(64,19,'underwriting_result','KES'),(65,20,'revenue','KES')],
    2025: [(55,1,'profit_loss','KES'),(69,15,'gross_premium','KES'),(70,16,'market_share','pct'),(71,17,'claims_paid','KES'),(72,18,'claims_incurred','KES'),(74,20,'underwriting_result','KES'),(75,21,'revenue','KES')],
}
BALANCE = {2024: [(69,'22 i'),(70,'22 ii'),(71,'22 iii'),(72,'22 iv')],2025: [(82,'25 ii'),(83,'25 iii')]}
REV = ['gross_direct_premium','inward_reinsurance','outward_reinsurance','net_written_premium','upr_bf','urr_first_reported','upr_cf','urr_second_reported','net_earned_premium','incurred_claims','net_commissions','management_expenses','reported_underwriting_result','investment_income','operating_profit']


def clean(value):
    return ' '.join(value.split())


def number(raw, unit):
    s = re.sub(r'[\s,]', '', raw)
    if s in ('', '-', '–', '—'):
        return None, 'unreported'
    if s.startswith('(') and s.endswith(')'):
        s = '-' + s[1:-1]
    if not re.fullmatch(r'[+-]?\d+(?:\.\d+)?', s):
        return None, 'unparsed'
    return float(s) * (1000 if unit == 'KES' else 1), 'numeric'


def read_table(z, year, page):
    path = f'IRA_{year}Q1/page_{page:03}_table_01.csv'
    rows = list(csv.reader(io.StringIO(z.read(path).decode('utf-8-sig'))))
    h = next(i for i, r in enumerate(rows) if r and clean(r[0]).lower() == 'company')
    return path, rows[h], rows[h+1:]


def observation(year,page,appendix,path,entity,group,grain,measure,field,raw,unit):
    val,status=number(raw,unit)
    return dict(source_id=f'IRA_{year}Q1',period_end=f'{year}-03-31',pdf_page=page,appendix=appendix,source_file=path,entity_name=entity,entity_group=group,grain=grain,measure=measure,field=field,raw_value=raw,value=val,unit=unit,cell_status=status)


def build(bundle, output):
    facts=[]; revenue=[]; mappings=[]; names={}
    with ZipFile(bundle) as z:
        for year, tables in MAP.items():
            names[year]={}
            for page, appendix, measure, unit in tables:
                path, header, rows=read_table(z,year,page)
                group=None; seen=set()
                mappings.append((year,page,appendix,measure,'entity' if measure in ('revenue','profit_loss') else 'entity_class','extracted header reviewed'))
                for r in rows:
                    name=clean(r[0])
                    if name in ('INSURERS','REINSURERS'):
                        group=name.lower(); continue
                    if not name or name.lower().startswith(('amounts','figures')):
                        continue
                    if group is None or len(r)!=len(header):
                        raise ValueError(f'Unexpected row structure: {path}: {name}')
                    if (group,name) in seen: raise ValueError(f'Duplicate entity {path}: {name}')
                    seen.add((group,name))
                    grain='published_grand_total' if name=='GRAND TOTAL' else 'group_total' if name=='TOTAL' else 'entity'
                    if measure=='revenue':
                        if len(header)!=16 or clean(header[9])!='Net Earned Premium Income' or clean(header[13])!='Underwriting Profit /(Loss)':
                            raise ValueError(f'Unexpected revenue header: {path}')
                        fields=REV
                        if grain=='entity': names[year][name]=group
                        row=dict(source_id=f'IRA_{year}Q1',period_end=f'{year}-03-31',pdf_page=page,appendix=appendix,entity_name=name,entity_group=group,grain=grain)
                        for field,raw in zip(fields,r[1:]): row[field]=number(raw,'KES')[0]
                        revenue.append(row)
                    else: fields=[clean(x) for x in header[1:]]
                    for field,raw in zip(fields,r[1:]):
                        u='pct' if field=='Market Share (%)' else unit
                        facts.append(observation(year,page,appendix,path,name,'all' if grain=='published_grand_total' else group,grain,measure,field,raw,u))
            for page,appendix in BALANCE[year]:
                path,header,rows=read_table(z,year,page)
                mappings.append((year,page,appendix,'balance_sheet','entity','partial extraction' if year==2025 else 'extracted header reviewed'))
                for r in rows:
                    field=clean(r[0])
                    if not field or field.lower().startswith(('amounts','continued')): continue
                    if len(r)!=len(header): raise ValueError(f'Unexpected balance row: {path}')
                    for name,raw in zip(header[1:],r[1:]):
                        name=clean(name)
                        facts.append(observation(year,page,appendix,path,name,names[year].get(name,'unmapped'),'published_total' if name=='TOTAL' else 'entity','balance_sheet',field,raw,'KES'))
    fact=pd.DataFrame(facts); rev=pd.DataFrame(revenue)
    fact['source_entity_name']=fact.entity_name
    # The final D was displaced into the Aviation cell in both market-share tables.
    alias=(fact.measure=='market_share') & (fact.entity_name=='CANNON GENERAL INSURANCE (K) LIMITE')
    fact.loc[alias,'entity_name']='CANNON GENERAL INSURANCE (K) LIMITED'
    fact['entity_name_status']='as_extracted'
    fact.loc[alias,'entity_name_status']='reviewed_extraction_alias'
    key=['source_id','pdf_page','entity_name','entity_group','measure','field']
    if fact.duplicated(key).any(): raise ValueError('Duplicate source-level facts')
    cols=['net_earned_premium','incurred_claims','net_commissions','management_expenses']
    valid=rev[cols].notna().all(axis=1)&rev.net_earned_premium.gt(0)
    rev['ratio_status']='missing_component'
    rev.loc[rev.net_earned_premium.notna()&rev.net_earned_premium.le(0),'ratio_status']='nonpositive_earned_premium'
    rev.loc[valid,'ratio_status']='calculable'
    denominator=rev.net_earned_premium.where(valid)
    rev['loss_ratio_pct']=100*rev.incurred_claims/denominator
    rev['expense_ratio_pct']=100*(rev.net_commissions+rev.management_expenses)/denominator
    rev['combined_ratio_pct']=rev.loss_ratio_pct+rev.expense_ratio_pct
    rev['reconciliation_difference_kes']=rev.net_earned_premium-rev.incurred_claims-rev.net_commissions-rev.management_expenses-rev.reported_underwriting_result
    output=Path(output); output.mkdir(parents=True,exist_ok=True)
    fact.to_csv(output/'source_facts.csv',index=False)
    rev.to_csv(output/'revenue_accounts.csv',index=False)
    rev[(rev.grain=='entity')&(rev.entity_group=='insurers')].to_csv(output/'insurer_performance.csv',index=False)
    fact[fact.measure.isin(['gross_premium','claims_paid','claims_incurred','underwriting_result','reported_claims_ratio','market_share']) & (fact.grain=='entity') & ~fact.field.isin(['Total','Market Share (%)'])].to_csv(output/'entity_class_performance.csv',index=False)
    fact[fact.measure=='balance_sheet'].to_csv(output/'financial_position.csv',index=False)
    pd.DataFrame(mappings,columns=['year','pdf_page','appendix','measure','grain','mapping_status']).to_csv(output/'table_mapping.csv',index=False)
    fact.groupby(['source_id','measure','cell_status'],dropna=False).size().rename('cells').reset_index().to_csv(output/'data_quality_report.csv',index=False)
    print('Source facts:',len(fact),'Revenue rows:',len(rev))
    print(rev[(rev.grain=='entity')&(rev.entity_group=='insurers')].groupby(['period_end','ratio_status']).size().to_string())
    print('Unparsed cells:',int(fact.cell_status.eq('unparsed').sum()))
    return fact,rev


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle',type=Path,default=ROOT/'data/interim/phase3_review/phase3_review.zip')
    parser.add_argument('--output',type=Path,default=ROOT/'data/processed')
    args=parser.parse_args(); build(args.bundle,args.output)
