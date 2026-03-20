#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, sys
import argparse
from tomlkit import datetime
from storage import JSONStorage
from models import Order, Product, Demand

def print_help():
    print("🚀 v1.0 指令使用說明:")
    print(f"  {'add-prod':<15} <名稱> <箱入數> <單價>")
    print(f"  {'demand':<15} <商品ID> <使用者> <數量>")
    print(f"  {'status':<15} <商品ID>")
    print(f"  {'delete-prod':<15} <商品ID> (連帶刪除認購)")
    print(f"  {'cancel-demand':<15} <商品ID> <使用者>")
    print(f"  {'clear':<15} 重置所有資料庫內容")
    print("-"*50)
    print("範例: python main.py add-prod 蛋黃酥 10 50")
    print("="*50 + "\n")

def main():
    # db = JSONStorage()
    # args = sys.argv[1:]
    # if not args:
    #     print_help()
    #     return

    # cmd = args[0]

    # try:
    #     if cmd == "add-prod":
    #         if len(args) < 4:
    #             print("❌ 錯誤: [add-prod] 需要 3 個參數: <名稱> <箱入數> <單價>")
    #             return
            
    #         name = args[1]
    #         try:
    #             size = int(args[2])
    #             price = int(args[3])
    #             if size <= 0 or price < 0:
    #                 raise ValueError("數值必須為正數")
    #         except ValueError as e:
    #             print(f"❌ 參數格式錯誤: {e}")
    #             return

    #         pid = db.add_product(Product(0, name, size, price))
    #         print(f"✅ 成功上架: {name} (系統分配 ID: {pid})")

    #     elif cmd == "demand":
    #         if len(args) < 4:
    #             print("❌ 錯誤: [demand] 需要 3 個參數: <商品ID> <使用者> <數量>")
    #             return
            
    #         try:
    #             pid, user, qty = int(args[1]), args[2], int(args[3])
    #             if qty <= 0:
    #                 print("❌ 錯誤: 認購數量必須大於 0")
    #                 return
    #         except ValueError:
    #             print("❌ 錯誤: ID 與數量必須為數字")
    #             return

    #         prod = db.data["products"].get(pid)
    #         if not prod:
    #             print(f"❌ 錯誤: 找不到商品 ID {pid}")
    #             return

    #         # 1. 執行存檔
    #         db.add_demand(Demand(user, pid, qty))
            
    #         # 2. 計算目前該商品的所有認購總和
    #         all_demands = [d for d in db.data["demands"] if d.pid == pid]
    #         total_qty = sum(d.qty for d in all_demands)
            
    #         # 3. 呼叫 Model 邏輯計算進度
    #         res = prod.get_progress(total_qty)
            
    #         # 4. 顯示 Response (這行最重要！)
    #         print(f"\n✅ {user} 認購成功！")
    #         print(f"📦 商品: {prod.name} | 此次認購: {qty}")
    #         print(f"📊 目前總計: {total_qty} (第 {res['cycle']} 箱進度: {res['percent']:.1f}%)")
            
    #         if res['is_full']:
    #             print("🎊 恭喜！本箱已達標，可以準備成團囉！")
    #         print("-" * 30)

    #     elif cmd == "clear":
    #         if input("確定清空？(y/n): ").lower() == 'y':
    #             if os.path.exists(db.path): os.remove(db.path)
    #             print("🧹 資料已重置")

    #     elif cmd == "status":
    #         # 格式: python main.py status 1
    #         if len(args) < 2:
    #             print("❌ 錯誤: 請提供商品 ID (例如: status 1)")
    #             return
            
    #         pid = int(args[1])
    #         prod = db.data["products"].get(pid)
    #         if not prod:
    #             print(f"❌ 錯誤: 找不到商品 ID {pid}")
    #             return
            
    #         # 統計該商品的所有認購
    #         relevant_demands = [d for d in db.data["demands"] if d.pid == pid]
    #         total_qty = sum(d.qty for d in relevant_demands)
    #         res = prod.get_progress(total_qty)
            
    #         print(f"--- 📦 商品狀態: {prod.name} (ID: {pid}) ---")
    #         print(f"💰 單價: {prod.price} | 每箱容量: {prod.pack_size}")
    #         print(f"📈 累計認購數: {total_qty}")
    #         print(f"📊 循環進度: 第 {res['cycle']} 箱 ({res['percent']:.1f}%)")
    #         print(f"👥 認購清單: {[f'{d.user}({d.qty})' for d in relevant_demands]}")

    #     elif cmd == "delete-prod":
    #         # 範例: python main.py delete-prod 1
    #         pid = int(args[1])
    #         if db.delete_product(pid):
    #             print(f"🗑️ 已刪除商品 ID {pid} 及其所有認購紀錄。")
    #         else:
    #             print(f"❌ 找不到商品 ID {pid}")

    #     elif cmd == "cancel-demand":
    #         # 範例: python main.py cancel-demand 1 Alice
    #         pid, user = int(args[1]), args[2]
    #         if db.remove_demand(pid, user):
    #             print(f"✅ 已取消 {user} 對商品 {pid} 的認購。")
    #         else:
    #             print(f"❌ 找不到該筆認購紀錄")
    
    #     elif cmd == "report-prod":
    #         if len(args) < 2:
    #             print("❌ 錯誤: [report-prod] 需要商品 ID"); return
            
    #         pid = int(args[1])
    #         prod = db.data["products"].get(pid)
    #         if not prod:
    #             print(f"❌ 錯誤: 找不到商品 ID {pid}"); return

    #         # 依下單順序取得需求
    #         all_demands = [d for d in db.data["demands"] if d.pid == pid]
    #         total_demand = sum(d.qty for d in all_demands)
            
    #         # 實際採購量 (整數箱)
    #         actual_buy = (total_demand // prod.pack_size) * prod.pack_size
    #         remaining_quota = actual_buy

    #         print(f"\n{'='*60}")
    #         print(f" 📋 【優先權採購清單】 {prod.name} (ID: {pid})")
    #         print(f" 📦 採購單位: {prod.pack_size} 件/箱 | 總需求: {total_demand}")
    #         print(f" ✅ 最終採購: {actual_buy} 件 (共 {actual_buy // prod.pack_size if actual_buy > 0 else 0} 箱)")
    #         print("-" * 60)
    #         print(f" {'順序':<4} | {'客戶':<12} | {'需求':<6} | {'獲配':<6} | {'狀態'}")
            
    #         for i, d in enumerate(all_demands, 1):
    #             allocated = min(d.qty, remaining_quota)
    #             remaining_quota -= allocated
    #             status = "✅ 成功" if allocated == d.qty else ("⚠️ 部分" if allocated > 0 else "❌ 未成團")
    #             print(f" [{i:0>2}] | {d.user:<14} | {d.qty:<8} | {allocated:<8} | {status}")
            
    #         print(f"{'='*60}\n")

    #     elif cmd == "report-user":
    #         if len(args) < 2:
    #             print("❌ 錯誤: [report-user] 需要客戶名稱"); return
            
    #         target_user = args[1]
    #         print(f"\n{'='*60}")
    #         print(f" 👤 【個人取貨通知】 客戶: {target_user}")
    #         print("-" * 60)
    #         print(f" {'商品':<12} | {'原需求':<6} | {'實際獲配':<6} | {'小計'}")
            
    #         total_bill = 0
    #         found = False
            
    #         # 對於該使用者的每一項產品，都要重新跑一遍優先權分配
    #         pids = set(d.pid for d in db.data["demands"] if d.user == target_user)
    #         for pid in pids:
    #             prod = db.data["products"].get(pid)
    #             if not prod: continue
                
    #             # 重新模擬該產品的分配流程
    #             all_p_demands = [d for d in db.data["demands"] if d.pid == pid]
    #             total_p_demand = sum(d.qty for d in all_p_demands)
    #             quota = (total_p_demand // prod.pack_size) * prod.pack_size
                
    #             # 找出目前這個 user 在分配序列中的位置
    #             user_allocated = 0
    #             for d in all_p_demands:
    #                 gain = min(d.qty, quota)
    #                 quota -= gain
    #                 if d.user == target_user:
    #                     user_allocated = gain
    #                     found = True
    #                     break
                
    #             if user_allocated > 0:
    #                 subtotal = user_allocated * prod.price
    #                 total_bill += subtotal
    #                 print(f" {prod.name:<14} | {d.qty:<8} | {user_allocated:<10} | ${subtotal}")

    #         if not found:
    #             print(" 📭 目前尚無成功成團的商品。")
    #         else:
    #             print("-" * 60)
    #             print(f" 💰 總計應付金額: {total_bill} 元")
    #         print(f"{'='*60}\n")

    #     else:
    #         print_help()

    # except IndexError:
    #     print("❌ 錯誤: 參數不足")
    #     print_help()
    # except Exception as e:
    #     print(f"❌ 發生非預期錯誤: {e}")

    db = JSONStorage()

    # 建立解析器
    parser = argparse.ArgumentParser(description="🚀 SDD 規範優化工具 v1.0")
    subparsers = parser.add_subparsers(dest="command", help="可用指令")

    # [add-prod] 指令
    add_parser = subparsers.add_parser("add-prod", help="上架新商品")
    add_parser.add_argument("name", type=str, help="商品名稱")
    add_parser.add_argument("size", type=int, help="箱入數 (需為正整數)")
    add_parser.add_argument("price", type=int, help="單價")

    # [demand] 指令
    demand_parser = subparsers.add_parser("demand", help="認購商品")
    demand_parser.add_argument("id", type=int, help="商品 ID")
    demand_parser.add_argument("user", type=str, help="使用者名稱")
    demand_parser.add_argument("quantity", type=int, help="認購數量")

    # [status] 指令
    status_parser = subparsers.add_parser("status", help="查看商品目前認購狀態")
    status_parser.add_argument("id", type=int, help="商品 ID")

    # [delete-prod] 指令
    del_prod_parser = subparsers.add_parser("delete-prod", help="刪除商品及其認購紀錄")
    del_prod_parser.add_argument("id", type=int, help="商品 ID")

    # [cancel-demand] 指令
    cancel_parser = subparsers.add_parser("cancel-demand", help="取消特定使用者的認購")
    cancel_parser.add_argument("id", type=int, help="商品 ID")
    cancel_parser.add_argument("user", type=str, help="使用者名稱")

    # [clear] 指令
    subparsers.add_parser("clear", help="重置所有資料庫內容")

    # 解析參數
    args = parser.parse_args()

    # --- 邏輯處理區 ---
    try:
        if args.command == "add-prod":
            if args.size <= 0 or args.price < 0:
                print("❌ 錯誤: 數值必須為正數")
                return
            pid = db.add_product(Product(0, args.name, args.size, args.price))
            print(f"✅ 成功上架: {args.name} (系統分配 ID: {pid})")

        elif args.command == "demand":
            pid, user, qty = args.id, args.user, args.quantity
            if qty <= 0:
                print("❌ 錯誤: 認購數量必須大於 0")
                return

            prod = db.data["products"].get(pid)
            if not prod:
                print(f"❌ 錯誤: 找不到商品 ID {pid}")
                return

            db.add_demand(Demand(user, pid, qty))
            all_demands = [d for d in db.data["demands"] if d.pid == pid]
            total_qty = sum(d.qty for d in all_demands)
            res = prod.get_progress(total_qty)
            
            print(f"\n✅ {user} 認購成功！")
            print(f"📦 商品: {prod.name} | 此次認購: {qty}")
            print(f"📊 目前總計: {total_qty} (第 {res['cycle']} 箱進度: {res['percent']:.1f}%)")
            if res['is_full']:
                print("🎊 恭喜！本箱已達標，可以準備成團囉！")

        elif args.command == "status":
            pid = args.id
            prod = db.data["products"].get(pid)
            if not prod:
                print(f"❌ 錯誤: 找不到商品 ID {pid}")
                return
            
            relevant_demands = [d for d in db.data["demands"] if d.pid == pid]
            total_qty = sum(d.qty for d in relevant_demands)
            res = prod.get_progress(total_qty)
            
            print(f"--- 📦 商品狀態: {prod.name} (ID: {pid}) ---")
            print(f"💰 單價: {prod.price} | 每箱容量: {prod.pack_size}")
            print(f"📈 累計認購數: {total_qty}")
            print(f"📊 循環進度: 第 {res['cycle']} 箱 ({res['percent']:.1f}%)")
            print(f"👥 認購清單: {[f'{d.user}({d.qty})' for d in relevant_demands]}")

        elif args.command == "delete-prod":
            if db.delete_product(args.id):
                print(f"🗑️ 已刪除商品 ID {args.id} 及其所有認購紀錄。")
            else:
                print(f"❌ 找不到商品 ID {args.id}")

        elif args.command == "cancel-demand":
            if db.remove_demand(args.id, args.user):
                print(f"✅ 已取消 {args.user} 對商品 {args.id} 的認購。")
            else:
                print(f"❌ 找不到該筆認購紀錄")

        elif args.command == "clear":
            if input("確定清空？(y/n): ").lower() == 'y':
                if os.path.exists(db.path): os.remove(db.path)
                print("🧹 資料已重置")

        else:
            parser.print_help()

    except Exception as e:
        print(f"❌ 發生非預期錯誤: {e}")

if __name__ == "__main__":
    main()
