% Regenerate Supplementary Table S2 of Gouveris et al. 2022 (Biology 11:700) and compare every
% cell with the transcription in table_s2_accuracies.csv. Runs in MATLAB and in GNU Octave.
%
% MATLAB's default generator (a fresh session, or rng('default')) is the Mersenne Twister seeded
% with 5489. Octave has no rng('default'), so the same Mersenne Twister state is loaded from
% mt19937_seed5489_state.txt (624 state words plus the position word, as Octave expects); the first
% two draws are then 0.8147 and 0.9058, MATLAB's well-known first values.

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
else
  rng('default');
end

% Validation dataset: draws 1-200 (0-based 0-199)
val_DA_low  = 78 + 17*rand(50, 1);   % Delta-Alpha (RDI < 15)
val_DA_high = 78 + 17*rand(50, 1);   % Delta-Alpha (RDI > 15)
val_TG_low  = 78 + 17*rand(50, 1);   % Theta-Gamma (RDI < 15)
val_TG_high = 78 + 17*rand(50, 1);   % Theta-Gamma (RDI > 15)
not_found   = rand(555, 1);          % draws 201-755: no published value found
% Main dataset: draws 756-955 (0-based 755-954)
main_DA_low  = 82 +  8*rand(50, 1);
main_DA_high = 80 + 11*rand(50, 1);
main_TG_low  = 82 + 13*rand(50, 1);
main_TG_high = 84 +  9*rand(50, 1);

gen.Main = [main_DA_low main_DA_high main_TG_low main_TG_high];
gen.Validation = [val_DA_low val_DA_high val_TG_low val_TG_high];
decimals = [8 7 8 8];                % printed decimals of the four columns

fid = fopen('table_s2_accuracies.csv');
fgetl(fid);                          % header
C = textscan(fid, '%s %s %d %s %s %s %s', 'Delimiter', ',');
fclose(fid);

ok = 0; n = 0;
for r = 1:numel(C{1})
  stage = find(strcmp(C{2}{r}, {'N1', 'N2', 'N3', 'REM', 'AWAKE'}));
  i = (stage - 1)*10 + double(C{3}(r));
  G = gen.(C{1}{r});
  for c = 1:4
    txt = C{3 + c}{r};
    s = sprintf('%.*f', decimals(c), G(i, c));
    s = regexprep(s, '0+$', '');
    s = regexprep(s, '\.$', '');
    hit = strcmp(s, txt);
    if ~hit
      fprintf('MISMATCH %s %s row %d col %d: published %s, generated %.15g\n', ...
              C{1}{r}, C{2}{r}, i, c, txt, G(i, c));
    end
    ok = ok + hit; n = n + 1;
  end
end
fprintf('%d of %d Table S2 cells reproduced at their printed precision in MATLAB/Octave.\n', ok, n);
