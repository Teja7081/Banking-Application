from rest_framework import viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth.models import User
from .models import Account, Transaction
from .serializers import AccountSerializer, TransactionSerializer

class AccountViewSet(viewsets.ModelViewSet):
    queryset = Account.objects.all()
    serializer_class = AccountSerializer
    permission_classes = [IsAuthenticated]

class TransactionViewSet(viewsets.ModelViewSet):
    queryset = Transaction.objects.all()
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def deposit(request):
    user = request.user
    amount = request.data.get('amount')
    if not amount or float(amount) <= 0:
        return Response({'error': 'Invalid amount'}, status=status.HTTP_400_BAD_REQUEST)
    account = Account.objects.get(user=user)
    account.balance += float(amount)
    account.save()
    Transaction.objects.create(to_account=account, amount=amount, transaction_type='deposit')
    return Response({'message': 'Deposit successful', 'balance': account.balance})

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def withdraw(request):
    user = request.user
    amount = request.data.get('amount')
    if not amount or float(amount) <= 0:
        return Response({'error': 'Invalid amount'}, status=status.HTTP_400_BAD_REQUEST)
    account = Account.objects.get(user=user)
    if account.balance < float(amount):
        return Response({'error': 'Insufficient balance'}, status=status.HTTP_400_BAD_REQUEST)
    account.balance -= float(amount)
    account.save()
    Transaction.objects.create(from_account=account, amount=amount, transaction_type='withdrawal')
    return Response({'message': 'Withdrawal successful', 'balance': account.balance})

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def transfer(request):
    user = request.user
    to_account_number = request.data.get('to_account')
    amount = request.data.get('amount')
    if not amount or float(amount) <= 0:
        return Response({'error': 'Invalid amount'}, status=status.HTTP_400_BAD_REQUEST)
    try:
        to_account = Account.objects.get(account_number=to_account_number)
    except Account.DoesNotExist:
        return Response({'error': 'Account not found'}, status=status.HTTP_404_NOT_FOUND)
    from_account = Account.objects.get(user=user)
    if from_account.balance < float(amount):
        return Response({'error': 'Insufficient balance'}, status=status.HTTP_400_BAD_REQUEST)
    from_account.balance -= float(amount)
    to_account.balance += float(amount)
    from_account.save()
    to_account.save()
    Transaction.objects.create(from_account=from_account, to_account=to_account, amount=amount, transaction_type='transfer')
    return Response({'message': 'Transfer successful', 'balance': from_account.balance})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def balance(request):
    account = Account.objects.get(user=request.user)
    return Response({'balance': account.balance})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def transaction_history(request):
    account = Account.objects.get(user=request.user)
    transactions = Transaction.objects.filter(from_account=account) | Transaction.objects.filter(to_account=account)
    serializer = TransactionSerializer(transactions, many=True)
    return Response(serializer.data)