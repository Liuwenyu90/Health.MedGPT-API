/*
 Navicat Premium Data Transfer

 Source Server         : 本机3308
 Source Server Type    : MySQL
 Source Server Version : 80020
 Source Host           : localhost:3308
 Source Schema         : health_medgpt

 Target Server Type    : MySQL
 Target Server Version : 80020
 File Encoding         : 65001

 Date: 29/05/2024 09:50:22
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- Table structure for llm_prompt
-- ----------------------------
DROP TABLE IF EXISTS `llm_prompt`;
CREATE TABLE `llm_prompt`  (
  `Id` bigint(0) NOT NULL AUTO_INCREMENT COMMENT 'PromptID',
  `PromptName` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT 'Prompt名称',
  `PromptIcon` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT 'Prompt图标',
  `PromptIntro` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT 'Prompt简介',
  `PromptContent` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT 'Prompt内容',
  `Sort` int(0) NULL DEFAULT NULL COMMENT '排序值（优先级从大到小）',
  `Status` int(0) NOT NULL COMMENT '状态（0：停用，1：正常）',
  `AddDate` datetime(0) NOT NULL COMMENT '添加日期',
  PRIMARY KEY (`Id`) USING BTREE
) ENGINE = InnoDB CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

SET FOREIGN_KEY_CHECKS = 1;
 