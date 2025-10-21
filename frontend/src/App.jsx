import { useState, useEffect } from 'react'
import './App.css'

function App() {
  const [users, setUsers] = useState([])
  const [loading, setLoading] = useState(false)
  const [newUser, setNewUser] = useState({
    name: ''
  })

  const API_BASE = 'http://localhost:5000';

  // Fetch users from backend
  const fetchUsers = async () => {
    setLoading(true)
    try {
      const response = await fetch(`${API_BASE}/users`)
      if (!response.ok) {
        throw new Error('Failed to fetch users')
      }
      const data = await response.json()
      setUsers(data)
      console.log('Users fetched:', data) // Debug log
    } catch (error) {
      console.error('Error fetching users:', error)
    } finally {
      setLoading(false)
    }
  }

  // Add new user
  const addUser = async () => {
    if (!newUser.name) {
      alert('Please enter a name')
      return
    }

    try {
      const response = await fetch(`${API_BASE}/users`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(newUser),
      })
      
      if (!response.ok) {
        throw new Error('Failed to add user')
      }
      
      const result = await response.json()
      console.log('User added:', result) // Debug log
      
      // Refresh the data by fetching again
      await fetchUsers()
      
      setNewUser({ name: '' })
      
    } catch (error) {
      console.error('Error adding user:', error)
      alert('Error adding user: ' + error.message)
    }
  }

  // Delete user
  const deleteUser = async (id) => {
    try {
      const response = await fetch(`${API_BASE}/users/${id}`, {
        method: 'DELETE',
      })
      
      if (!response.ok) {
        throw new Error('Failed to delete user')
      }
      
      // Refresh the data by fetching again
      await fetchUsers()
      
    } catch (error) {
      console.error('Error deleting user:', error)
      alert('Error deleting user: ' + error.message)
    }
  }

  // Format date for display
  const formatDate = (dateString) => {
    if (!dateString) return 'N/A';
    
    try {
      const date = new Date(dateString);
      if (isNaN(date.getTime())) {
        // If date is invalid, return raw string without timezone
        return String(dateString).split(' GMT')[0] || String(dateString);
      }
      return date.toLocaleString();
    } catch (error) {
      return String(dateString).split(' GMT')[0] || 'N/A';
    }
  }

  useEffect(() => {
    fetchUsers()
  }, [])

  const handleInputChange = (e) => {
    setNewUser({
      name: e.target.value
    })
  }

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      addUser()
    }
  }

  return (
    <div className='min-h-screen bg-white'>
      <div className='mt-20'>
        <div className='flex items-center justify-center gap-6'>
          <div className='text-center'>
            <h1 className='font-extrabold text-5xl text-gray-800'>Multi-container Application</h1>
            <p className='font-extrabold text-5xl text-gray-800'>with Docker</p>
          </div>
        </div>

        {/* Add User Form */}
        <div className='px-64 mt-12 bg-gray-50 p-6 rounded-lg shadow-sm'>
          <h3 className='text-lg font-semibold mb-4'>Add New User</h3>
          <div className='flex gap-4'>
            <input
              type="text"
              name="name"
              placeholder="Enter user name"
              value={newUser.name}
              onChange={handleInputChange}
              onKeyPress={handleKeyPress}
              className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <button
              onClick={addUser}
              className="bg-blue-500 text-white px-6 py-2 rounded-md hover:bg-blue-600 transition-colors"
            >
              Add User
            </button>
          </div>
        </div>

        {/* Users Table */}
        <div className='px-64 mt-8'>
          {loading ? (
            <div className="text-center py-8 text-gray-500">Loading users...</div>
          ) : (
            <div className="relative overflow-x-auto shadow-md sm:rounded-lg">
              <table className="w-full text-sm text-left rtl:text-right text-gray-500">
                <thead className="text-xs text-gray-700 uppercase bg-gray-50">
                  <tr>
                    <th scope="col" className="px-6 py-3">ID</th>
                    <th scope="col" className="px-6 py-3">Name</th>
                    <th scope="col" className="px-6 py-3">Created At</th>
                    <th scope="col" className="px-6 py-3">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {users.map((user, index) => (
                    <tr key={user.id || index} className="bg-white border-b border-gray-200 hover:bg-gray-50">
                      <td className="px-6 py-4 font-medium text-gray-900">
                        {user.id}
                      </td>
                      <td className="px-6 py-4 font-semibold text-gray-800">
                        {user.name}
                      </td>
                      <td className="px-6 py-4 text-gray-600">
                        {formatDate(user.created_at)}
                      </td>
                      <td className="px-6 py-4">
                        <button 
                          onClick={() => deleteUser(user.id)}
                          className="text-red-500 hover:text-red-700 font-medium px-3 py-1 rounded hover:bg-red-50 transition-colors"
                        >
                          Delete
                        </button>
                      </td>
                    </tr>
                  ))}
                  {users.length === 0 && (
                    <tr>
                      <td colSpan="4" className="px-6 py-8 text-center text-gray-500">
                        No users found. Add a user above!
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default App