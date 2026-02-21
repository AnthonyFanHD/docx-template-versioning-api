ALTER TABLE public.template_variables
    ADD load_ai smallint NOT NULL DEFAULT 0;
ALTER TABLE public.file_version_variables
    ADD load_ai smallint NOT NULL DEFAULT 0;

update template_variables
set load_ai = 1
where "name" in ('ASSETS_QUALITY_DETAIL', 'PROFITABILITY_DETAIL', 'CASH_DEBT_DETAIL', 'BASE_DES');
update file_version_variables
set load_ai = 1
where "name" in ('ASSETS_QUALITY_DETAIL', 'PROFITABILITY_DETAIL', 'CASH_DEBT_DETAIL', 'BASE_DES');
