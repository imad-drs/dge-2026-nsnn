% DGE quick calcs (MATLAB / Octave). Default factors are typical values: VERIFY.
% Usage: run this file to load the functions as handles, then call e.g. payback(12e6, 1.36e6)
F.grid_kgco2_per_kwh = 0.55;   % Algeria grid [ASSUMPTION]
F.gas_kgco2_per_nm3  = 2.0;
F.diesel_kgco2_per_l = 2.68;
F.pv_yield           = 1700;   % kWh/kWp/yr, northern Algeria [ESTIMATE]

energy_kwh   = @(P_kw, h) P_kw .* h;
heat_kwh     = @(m_kg, dT, cp) m_kg .* cp .* dT ./ 3600;          % cp in kJ/kg/K
vsd_ratio    = @(speed_ratio) speed_ratio.^3;
pv_kwp       = @(kwh) kwh ./ F.pv_yield;
co2_elec_t   = @(kwh) kwh .* F.grid_kgco2_per_kwh ./ 1000;
co2_gas_t    = @(nm3) nm3 .* F.gas_kgco2_per_nm3 ./ 1000;
co2_diesel_t = @(L) L .* F.diesel_kgco2_per_l ./ 1000;
payback      = @(capex, savings) capex ./ savings;
crf          = @(r, n) r.*(1+r).^n ./ ((1+r).^n - 1);
npv          = @(capex, cf, n, r) -capex + sum(cf ./ (1+r).^(1:n));
lcoe         = @(capex, opex, kwh, n, r) (capex .* crf(r,n) + opex) ./ kwh;

% Example: desalination 50,000 m3/day at 3.5 kWh/m3
E = energy_kwh(50000*3.5/24, 24*365);
fprintf('Desal energy %.1f GWh/yr, CO2 %.0f t/yr\n', E/1e6, co2_elec_t(E));
fprintf('PV 20 MWp payback at 0.04 $/kWh: %.1f yr\n', payback(12e6, 20000*F.pv_yield*0.04));
