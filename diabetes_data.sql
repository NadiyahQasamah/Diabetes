-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Waktu pembuatan: 10 Sep 2025 pada 05.10
-- Versi server: 10.4.28-MariaDB
-- Versi PHP: 8.2.4

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `diabetes_model`
--

-- --------------------------------------------------------

--
-- Struktur dari tabel `diabetes_data`
--

CREATE TABLE `diabetes_data` (
  `id` int(11) NOT NULL,
  `Pregnancies` int(11) DEFAULT NULL,
  `Glucose` int(11) DEFAULT NULL,
  `BloodPressure` int(11) DEFAULT NULL,
  `SkinThickness` int(11) DEFAULT NULL,
  `Insulin` int(11) DEFAULT NULL,
  `BMI` decimal(5,2) DEFAULT NULL,
  `DiabetesPedigreeFunction` decimal(4,2) DEFAULT NULL,
  `Age` int(11) DEFAULT NULL,
  `Outcome` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data untuk tabel `diabetes_data`
--

INSERT INTO `diabetes_data` (`id`, `Pregnancies`, `Glucose`, `BloodPressure`, `SkinThickness`, `Insulin`, `BMI`, `DiabetesPedigreeFunction`, `Age`, `Outcome`) VALUES
(1, 2, 120, 70, 20, 79, 25.60, 0.35, 30, 0),
(2, 4, 150, 85, 30, 130, 33.10, 0.67, 45, 1),
(3, 1, 100, 60, 15, 60, 22.40, 0.25, 25, 0),
(4, 3, 130, 78, 25, 100, 28.50, 0.51, 35, 1),
(5, 0, 90, 65, 18, 50, 21.20, 0.18, 22, 0),
(6, 5, 160, 90, 32, 150, 35.00, 0.85, 50, 1);

--
-- Indexes for dumped tables
--

--
-- Indeks untuk tabel `diabetes_data`
--
ALTER TABLE `diabetes_data`
  ADD PRIMARY KEY (`id`);

--
-- AUTO_INCREMENT untuk tabel yang dibuang
--

--
-- AUTO_INCREMENT untuk tabel `diabetes_data`
--
ALTER TABLE `diabetes_data`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
