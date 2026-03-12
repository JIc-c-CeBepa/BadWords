-- MySQL dump 10.13  Distrib 8.0.42, for Win64 (x86_64)
--
-- Host: 127.0.0.1    Database: toxicity_app
-- ------------------------------------------------------
-- Server version	9.3.0

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `comments`
--

DROP TABLE IF EXISTS `comments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `comments` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created_at` datetime NOT NULL,
  `comment_text` text NOT NULL,
  `keras_threshold` float NOT NULL,
  `keras_insult` float NOT NULL,
  `keras_threat` float NOT NULL,
  `keras_obscenity` float NOT NULL,
  `keras_is_toxic` tinyint(1) NOT NULL,
  `hf_label` varchar(64) NOT NULL,
  `hf_score` float NOT NULL,
  `hf_is_toxic` tinyint(1) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=16 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `comments`
--

LOCK TABLES `comments` WRITE;
/*!40000 ALTER TABLE `comments` DISABLE KEYS */;
INSERT INTO `comments` VALUES (7,'2026-03-06 08:44:13','капец',0.5,0.00113385,0.000639287,0.000496694,0,'neutral',0.999389,0),(8,'2026-03-06 09:15:46','скотина! что сказать',0.5,0.923874,0.0146722,0.00947044,1,'toxic',0.979352,1),(9,'2026-03-06 09:16:35','баран я тебя люблю',0.5,0.781035,0.0320364,0.035097,1,'neutral',0.569859,0),(10,'2026-03-06 09:17:03','баран я тебя ненавижу',0.5,0.823103,0.0258016,0.0293452,1,'toxic',0.984812,1),(11,'2026-03-06 09:17:27','я тебя найду',0.5,0.177207,0.00588691,0.0068899,0,'neutral',0.99462,0),(12,'2026-03-06 09:17:38','я тебя найду и накажу',0.5,0.20204,0.00640073,0.00777063,0,'neutral',0.979888,0),(13,'2026-03-06 09:17:49','я тебя найду и побью',0.5,0.20204,0.00640073,0.00777063,0,'toxic',0.948428,1),(14,'2026-03-06 09:18:12','я тебя люблю',0.5,0.072624,0.0030876,0.00378761,0,'neutral',0.999673,0),(15,'2026-03-06 09:19:30','урод я тебя побью',0.5,0.984678,0.0400688,0.0129759,1,'toxic',0.994606,1);
/*!40000 ALTER TABLE `comments` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-03-12 21:16:55
