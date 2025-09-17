from flask import Blueprint, render_template, request, redirect, url_for, flash
from .db import get_collection, to_object_id
from datetime import datetime

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
	return render_template('index.html')


# Transactions
@bp.route('/transactions')
def transactions_list():
	transactions = list(get_collection('transactions').find().sort('date', -1))
	return render_template('transactions/list.html', transactions=transactions)


@bp.route('/transactions/new', methods=['GET', 'POST'])
def transactions_new():
	if request.method == 'POST':
		form = request.form
		data = {
			'description': form.get('description', '').strip(),
			'amount': float(form.get('amount') or 0),
			'category': form.get('category', '').strip(),
			'date': datetime.fromisoformat(form.get('date') or datetime.utcnow().date().isoformat()),
		}
		get_collection('transactions').insert_one(data)
		flash('Transaction created', 'success')
		return redirect(url_for('main.transactions_list'))
	categories = list(get_collection('categories').find().sort('name', 1))
	return render_template('transactions/form.html', tx=None, categories=categories)


@bp.route('/transactions/<id>/edit', methods=['GET', 'POST'])
def transactions_edit(id):
	tx = get_collection('transactions').find_one({'_id': to_object_id(id)})
	if not tx:
		flash('Transaction not found', 'danger')
		return redirect(url_for('main.transactions_list'))
	if request.method == 'POST':
		form = request.form
		update = {
			'description': form.get('description', '').strip(),
			'amount': float(form.get('amount') or 0),
			'category': form.get('category', '').strip(),
			'date': datetime.fromisoformat(form.get('date') or datetime.utcnow().date().isoformat()),
		}
		get_collection('transactions').update_one({'_id': tx['_id']}, {'$set': update})
		flash('Transaction updated', 'success')
		return redirect(url_for('main.transactions_list'))
	categories = list(get_collection('categories').find().sort('name', 1))
	return render_template('transactions/form.html', tx=tx, categories=categories)


@bp.route('/transactions/<id>/delete', methods=['POST'])
def transactions_delete(id):
	get_collection('transactions').delete_one({'_id': to_object_id(id)})
	flash('Transaction deleted', 'success')
	return redirect(url_for('main.transactions_list'))


# Categories
@bp.route('/categories', methods=['GET', 'POST'])
def categories():
	col = get_collection('categories')
	if request.method == 'POST':
		name = (request.form.get('name') or '').strip()
		if name:
			col.update_one({'name': name}, {'$setOnInsert': {'name': name}}, upsert=True)
			flash('Category saved', 'success')
		return redirect(url_for('main.categories'))
	cats = list(col.find().sort('name', 1))
	return render_template('categories/list.html', categories=cats)


# Budgets
@bp.route('/budgets', methods=['GET', 'POST'])
def budgets():
	col = get_collection('budgets')
	if request.method == 'POST':
		category = (request.form.get('category') or '').strip()
		month = (request.form.get('month') or '').strip()  # YYYY-MM
		amount = float(request.form.get('amount') or 0)
		if category and month:
			col.update_one({'category': category, 'month': month}, {'$set': {'amount': amount}}, upsert=True)
			flash('Budget saved', 'success')
		return redirect(url_for('main.budgets'))
	items = list(col.find().sort([('month', -1), ('category', 1)]))
	return render_template('budgets/list.html', budgets=items)


# Dashboard
@bp.route('/dashboard')
def dashboard():
	from pymongo import ASCENDING
	col_tx = get_collection('transactions')
	col_b = get_collection('budgets')
	# Aggregate spend per category current month
	month = datetime.utcnow().strftime('%Y-%m')
	start = datetime.strptime(month + '-01', '%Y-%m-%d')
	end = datetime(start.year + (1 if start.month == 12 else 0), 1 if start.month == 12 else start.month + 1, 1)
	spend = list(col_tx.aggregate([
		{'$match': {'date': {'$gte': start, '$lt': end}}},
		{'$group': {'_id': '$category', 'total': {'$sum': '$amount'}}},
		{'$sort': {'total': -1}}
	]))
	budgets = list(col_b.find({'month': month}).sort('category', ASCENDING))
	return render_template('dashboard.html', spend=spend, budgets=budgets, month=month)
