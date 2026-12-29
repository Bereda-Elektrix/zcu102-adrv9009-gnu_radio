clear;
clc;
cloase all;
load("pomiar_szum_3GHz_kabel_dluzszy_duzy_nr.mat")
Fs=61.44e6;
Bandwidth=9e6;
Max_Lag=100;
x = complex(double(d.axi_adrv9009_rx_hpc_voltage0_i(:)), double(d.axi_adrv9009_rx_hpc_voltage0_q(:)));
y = complex(double(d.axi_adrv9009_rx_hpc_voltage0_i(:)), double(d.axi_adrv_9009_rx_hpc_voltage0_q(:)));
assert(numel(x) == numel(y), 'Rozne dlugosci kanalow');
assert(all(isfinite(x)) && all(isfinite(y)), 'niepoprawne probki');
%usunięcie składowej stałej
x = x - mean(x);
y = y - mean(y);
N = numel(x);
Ts = 1/Fs;
fprintf('Analiza RX1 / RX@ ADRV9009\n');
fprintf('Fs :%2.f MS/s\n', Fs/1e6);
fprintf('Liczba probek : %d\n', N);
fprintf('Czas pojedynczej : %.3f ns\n', Ts*1e9);
fprintf('Czas zapisu : %.6f ms\n', N/Fs*1e3);
fprintf('pasmo analizy : +/-%.1f MHz\n', Bandwidth/1e6);
if mod(N,2) == 0
      f = (-N/2:N/2-1).' * Fs/N;
else
      f = (-(N-1)/2:(N-1)/2).' * Fs/N;

end


f_MHz =f/1e6;
fprintf('Rozdzielczosc FFT : %.3f kHz\n', Fs/N/1e3);
% FFT oryginalnych sygnalow
Xraw = fftshift(fft(x));
Yraw = fftshift(fft(y));
% Filtr FFT +/- 18MHz
 maska = abs(f) <= BW;
 Xf = Xraw .* maska;
 Yf = Yraw .* maska;
 %powrót do czasu
 x18 = x18 - mean(x18);
 y18 = y18 - mean(y18);
 %Statystyki
 rms_x = sqrt(mean(abs(x).^2));
 rms_y = sqrt(mean(abs(y).^2));
 rms_x18 = sqrt(mean(abs(x18).^2));
 rms_y18 = sqrt(mean(abs(y18).^2));
 fprintf('\n--- RMS ---\n');
 fprintf('RX1 przed filtrem : %.6f\n' rms_x);
 fprintf('RX2 przed filtrem : %.6f\n' rms_y);
 fprintf('RX1 po =/-18 MHz : .6f\n', rms_x18);
 fprintf('RX2 o =/-18 MHz : .6f\n', rms_y18);
 fprintf('RX2/RX1 po filtrze : %.3f dB\n', 20*log10(rms_y18/rms_x18));
 %widmo, okno Hann
 w = 0.5 - 0.5*cos(2*pi*(0:N-1)'/(N-1));
 X_before = fftshift(fft(x .* w));
 Y_before = fftshift(fft(y .* w));
 X_after = fftshift(fft(x18 .* w));
 Y_after = fftshift(fft(y18 .* w));
 X_before = abs(X_before) /sum(w);
 Y_before = abs(Y_before) /sum(w);
 X_after = abs(X_before)/sum(w);
 Y_after = abs(Y_after)/ sum(w);
 %rysunek 1 - Widma przed i po
 figure('Name', 'Widma przed i po filtracji ');
 subplot(2,1,1);
 plot(f_MHz, 20*log10(max(X-before,eps)),'b');
 hold on;
 plot(f_MHz, 20*log10(max(X_after,eps)), 'r');
 hold off;
 grid on;
 xlabel('Czestotliwosc wzgledem LO [MHz]');
 ylabel('Amplituda [dB]');
 title('RX1');
 legend('Przed filtrem', 'Po =/- 18 MHz');
 xlim([-Fs/2 Fs/2]/1e6);
 subplot(2,1,2);
 plot(f_MHz, 20*log10(max(Y_before,eps)), 'b');
hold on;
plot(f_MHz, 20*log10(max(Y_after,eps)), 'r');
hold off;
grid on;
xlabel('Czestotliwosc wzgledem LO [MHz]');
ylabel('Amplituda [dB]');
title('RX2');
legend('Przed filtrem','Po +/-18 MHz');
xlim([-Fs/2 Fs/2]/1e6);
%rysunek 2 -zoom = +/- 25 MHz
figure('Name','Widma - okolica +/-18 MHz');
subplot(2,1,1);
plot(f_MHz,20*log10(max(X_before,eps)),'b');
hold on;
plot(f_MHz,20*log10(max(X_after,eps)),'r');
yl = ylim;
plot([-18 -18],yl,'--k');
plot([18 18],yl,'--k');
hold off;
grid on;
xlim([-25 25]);
xlabel('Czestotliwosc [MHz]');
ylabel('Amplituda [dB]');
title('RX1 - zoom');
legend('Przed','Po','-18 MHz','+18 MHz');
%rysunek 3 korelacja RX2 względem rx1
energia = sqrt(sum(abs(x18).^2) * sum(abs(y18).^2));
asert(energia > 0, 'Brak energii w pasmie =/-18 MHz');
L = 2^nextpow2(2*N-1);
c = ifft(fft(y18,L) .* conj(fft(x18,L)));
r = [c(L-N+2:L); c(1:N)]/ energia;
lags = (-(N-1):(N-1)).';
tau_ns = lags/Fs*1e9;
tau_us = tau_ns/1000;
[pik,k]= max(abs(r));
lag_max = lags(k);
delay_corr = lag_max/Fs;
fprintf('\n--- KORELACJA +/-18 MHz ---\n');
fprintf('Maksimum |r|        : %.6f\n', pik);
fprintf('Lag maksimum        : %d probek\n', lag_max);
fprintf('Opoznienie          : %.3f ns\n', ...
        delay_corr*1e9);
fprintf('Faza maksimum       : %.3f deg\n', ...
        angle(r(k))*180/pi);
% Największa korelacja w pobliżu zera.
idx_local = abs(lags) <= MAX_LAG;
r_local = r(idx_local);
lags_local = lags(idx_local);
[pik_local,k_local] = max(abs(r_local));
lag_local = lags_local(k_local);
delay_local = lag_local/Fs;
fprintf('\n--- KORELACJA W POBLIZU ZERA ---\n');
fprintf('Zakres              : +/- %d probek\n', ...
        MAX_LAG);
fprintf('Maksimum |r|        : %.6f\n', pik_local);
fprintf('Lag                 : %d probek\n', ...
        lag_local);
fprintf('Opoznienie          : %.3f ns\n', ...
        delay_local*1e9);
%rysunek 3 - korelacja
figure('Name','Korelacja RX2/RX1');
subplot(2,1,1);
plot(tau_us,abs(r));
grid on;
xlabel('Opoznienie [us]');
ylabel('|r_{21}|');
title('Korelacja po filtracji +/-18 MHz');
subplot(2,1,2);
plot(lags_local,abs(r_local),'.-');
grid on;
xlabel('Lag [probki]');
ylabel('|r_{21}|');
title(sprintf( 'Korelacja wokol zera - maksimum lag = %d', lag_local));
%analiza blokowa, cross spectrum + koherencja
%Długoś pojedyńczego bloku
NSEG = 4096;
if NSEG > N
    NSEG = floor(N/2);
end

% 50 procent overlap
STEP = floor(NSEG/2);
% Okno HANN
ws = 0.5 - 0.5*cos(2*pi*(0:NSEG -1)'/(NSEG -1));
% Akumulatory
Sxx = zeros(NSEG,1);
Syy = zeros(NSEG,1);
% Cross-spectrum:
% Y * conj(X)
Syx = zeros(NSEG,1);
nblocks = 0;
for start_idx = 1:STEP:(N-NSEG+1)
    idx = start_idx:(start_idx+NSEG-1);
    xs = x18(idx);
    ys = y18(idx);
    xs = xs - mean(xs);
    ys = ys - mean(ys);
    Xs = fftshift(fft(xs .* ws));
    Ys = fftshift(fft(ys .* ws));
    Sxx = Sxx + abs(Xs).^2;
    Syy = Syy + abs(Ys).^2;
    Syx = Syx + Ys .* conj(Xs);
    nblocks = nblocks + 1;
end

assert(nblocks > 0,'Za malo danych dla NSEG');
Sxx = Sxx / nblocks;
Syy = Syy / nblocks;
Syx = Syx / nblocks;
%os częstotliwości analizy blokowej

if mod(NSEG,2) == 0
    fw = (-NSEG/2:NSEG/2-1).' * Fs/NSEG;
else
    fw = (-(NSEG-1)/2:(NSEG-1)/2).' Fs/NSEG;
end
fw_MHz = fw/1e6;
%PSD
% Do porownania wzglednego wystarcza normalizacja przez
% energie okna i Fs.

PSD_x = Sxx / (Fs*sum(ws.^2));
PSD_y = Syy / (Fs*sum(ws.^2));
%rysunek 4 - PSD
figure('Name', 'PSD RX1 / RX2');
plot(fw_MHz, 10*log10(max(PSD_x,eps)), 'b');
hold on;
plot(fw_MHz, 10*log10(max(PSD_y,eps)), 'r');
hold off;
grid on;
xlim([-25 25]);
xlabel('Czestotliwosc [MHz]');
ylabel('PSD [dB / Hz wzgledem jednostki zapisu');
title ('PSD RX1 / RX2');
legenda('RX1' ,'RX2');
%Koherencja
coh = abs(Syx).^2 ./max(Sxx .* Syy, eps);
% Bledy numeryczne moga minimalnie przekroczyc 1
coh = min(max(real(coh),0),1);
%rysunek 5 koherencja
figure('Name', 'Koherencja RX1 / RX2');
plot(fw_MHZ,coh);
grid on;
xlim([-18 18]);
ylim([0 1]);
xlabel('Czestotliwosc [MHZ]');
ylabel('Koherencja');
title('Koherencja RX1 / RX2 w pasmie +/- 18 MHz');
%Faza cross-spectrum
phase_rad = unwrap(angle(Syx));
phase_deg = phase_rad * 180/pi;
%wybór punktów do estymacji fazy
band = abs(fw) <= BW;
% Uzywamy tylko punktow gdzie koherencja jest sensowan.
COH_min = 0.20;
good = band & (coh >= COH_MIN) & isfinite(phase_rad);
%Estymacja opóznienia z nachylenia fazy
delay_phase = NaN;
phase_offset = NaN;

if sum(good) >= 3

    % phi(f) = a*f + b
    p = polyfit(fw(good),phase_rad(good),1);

    slope = p(1);
    phase_offset = p(2);

    % phi = phi0 - 2*pi*f*tau
    delay_phase = -slope/(2*pi);

end
fprintf('\n--- CROSS-SPECTRUM ---\n');

fprintf('Liczba blokow       : %d\n', nblocks);
fprintf('NSEG                : %d\n', NSEG);
fprintf('Rozdzielczosc       : %.3f kHz\n', Fs/NSEG/1e3);
fprintf('Prog koherencji     : %.2f\n', COH_MIN);
fprintf('Punkty dopasowania : %d\n', sum(good));

if isfinite(delay_phase)
    fprintf('Delay z fazy        : %.3f ns\n', delay_phase*1e9);
else
    fprintf('Delay z fazy        : BRAK WIARYGODNEGO DOPASOWANIA\n');
end

%rysunek 6 faza
figure('Name','Faza RX2 wzgledem RX1');
subplot(2,1,1);
plot(fw_MHz,phase_deg);
grid on;
xlim([-18 18]);
xlabel('Czestotliwosc [MHz]');
ylabel('Faza [deg]');
title('Faza cross-spectrum RX2/RX1');
subplot(2,1,2);
plot(fw_MHz,phase_deg,'b');
hold on;

if isfinite(delay_phase)
    phase_fit = polyval(p,fw);
    plot(fw_MHz, phase_fit*180/pi,'r','LineWidth',2);
end
% Pokaz punkty wykorzystane do dopasowania
plot(fw_MHz(good),phase_deg(good),'.g');
hold off;
grid on;
xlim([-18 18]);
xlabel('Czestotliwosc [MHz]');
ylabel('Faza [deg]');
if isfinite(delay_phase)
    title(sprintf('Dopasowanie fazy - delay = %.3f ns',delay_phase*1e9));
    legend('Faza','Dopasowanie','Punkty uzyte');
else
    title('Za mala koherencja do estymacji opoznienia');
end

%Wzgledna amplituda RX2/RX1
gain_ratio = 10*log10(max(Syy,eps) ./ max(Sxx,eps));

%rysunek 7 - RX2/RX1
figure('Name','Roznica amplitudy RX2 / RX1');
plot(fw_MHz,gain_ratio);
grid on;
xlim([-18 18]);
xlabel('Czestotliwosc [MHz]');
ylabel('RX2 / RX1 [dB]');
title('Wzgledny poziom RX2 wzgledem RX1');
% Konstelacja I/Q
% Pokaż maksymalnie 100000 próbek
NPLOT = min(N,1000000);
figure('Name','I/Q RX1 i RX2');
subplot(1,2,1);
plot(real(x18(1:NPLOT)), imag(x18(1:NPLOT)),'.');
grid on;
axis equal;
xlabel('I');
ylabel('Q');
title('RX1 I/Q');
subplot(1,2,2);
plot(real(y18(1:NPLOT)), imag(y18(1:NPLOT)),'.');
grid on;
axis equal;
xlabel('I');
ylabel('Q');
title('RX2 I/Q');
% Podsumowanie
band_coh = band & isfinite(coh);
mean_coh = mean(coh(band_coh));
max_coh  = max(coh(band_coh));
fprintf('\n');
fprintf('============================================\n');
fprintf('              PODSUMOWANIE\n');
fprintf('============================================\n');
fprintf('Pasmo               : +/- %.1f MHz\n', BW/1e6);
fprintf('RMS RX1             : %.6f\n', rms_x18);
fprintf('RMS RX2             : %.6f\n' rms_y18);
fprintf('RX2 / RX1           : %.3f dB\n', 20*log10(rms_y18/rms_x18));
fprintf('\n');
fprintf('Global max korelacji: %.6f\n', pik);
fprintf('Global lag          : %d probek\n', lag_max);
fprintf('Global delay        : %.3f ns\n', delay_corr*1e9);
fprintf('\n');
fprintf('Local max korelacji : %.6f\n', pik_local);
fprintf('Local lag           : %d probek\n', lag_local);
fprintf('Local delay         : %.3f ns\n', delay_local*1e9);
fprintf('\n');
fprintf('Srednia koherencja  : %.6f\n', mean_coh);
fprintf('Max koherencja      : %.6f\n', max_coh);
if isfinite(delay_phase)
    fprintf('Delay z fazy       : %.3f ns\n', delay_phase*1e9);
else
    fprintf('Delay z fazy        : niewyznaczony\n');
end
fprintf('============================================\n');
